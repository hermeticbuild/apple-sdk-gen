"""Project complete Objective-C protocols with nullability from paired Swift DocC declarations."""

import argparse
import json
from pathlib import Path
import re
import sqlite3

from frameworks.generate_docc_interfaces import PROTOCOL, member_key, project_protocols, selected_rows


DOCC_PREFIX = 'https://developer.apple.com/tutorials/data'
MEMBER_KIND = {'-': 'im', '+': 'cm', '.': 'py'}
AVAILABILITY = re.compile(r' API_AVAILABLE\([^;]*\)(?=;)')


def declaration_texts(page, language):
    sections = list(page.get('primaryContentSections', []))
    if language == 'occ':
        sections.extend(
            change['value']
            for variant in page.get('variantOverrides', []) if {'interfaceLanguage': 'occ'} in variant['traits']
            for change in variant['patch'] if change['path'].startswith('/primaryContentSections')
            and isinstance(change.get('value'), dict)
        )
    return [
        ''.join(token['text'] for token in item['tokens'])
        for section in sections if section.get('kind') == 'declarations'
        for item in section['declarations'] if language in item['languages']
    ]


def get_page(cache, path):
    row = cache.execute('SELECT data FROM cache WHERE url=?', (DOCC_PREFIX + path + '.json',)).fetchone()
    if not row:
        raise ValueError(f'missing pinned DocC page {path}')
    return json.loads(row[0])


def macos_platform(page):
    platform = next((item for item in page['metadata'].get('platforms', []) if item['name'] == 'macOS'), {})
    if platform.get('unavailable') or platform.get('isUnavailable') or platform.get('obsoletedAt'):
        raise ValueError(f'unsupported availability on {page["metadata"].get("externalID")}')
    return platform


def split_top_level(text, delimiter=','):
    depth = 0
    start = 0
    for index, char in enumerate(text):
        if char in '([{<':
            depth += 1
        elif char in ')]}' or char == '>' and text[index-1:index] != '-':
            depth -= 1
        elif not depth and char == delimiter:
            yield text[start:index].strip()
            start = index + 1
    if depth:
        raise ValueError(f'unbalanced declaration: {text}')
    if text[start:].strip():
        yield text[start:].strip()


def groups(text):
    depth = 0
    for index, char in enumerate(text):
        if char == '(':
            if depth == 0:
                start = index
            depth += 1
        elif char == ')':
            depth -= 1
            if depth == 0:
                yield start, index + 1, text[start+1:index]
    if depth:
        raise ValueError(f'unbalanced declaration: {text}')


def swift_signature(declaration):
    if ' var ' in ' ' + declaration:
        return [declaration.split('var ', 1)[1].split(': ', 1)[1].split(' {', 1)[0]]
    body = declaration.split('func ', 1)[1]
    _, end, args = next(groups(body))
    parameters = [argument.split(': ', 1)[1].split(' = ', 1)[0] for argument in split_top_level(args)]
    result = body[end:].strip().removeprefix('-> ')
    return [result, *parameters]


def annotate_type(objc, swift, pointer_aliases, *, parameter=False):
    if re.search(r'\b_?(?:nonnull|nullable|null_unspecified)\b', objc, re.I):
        raise ValueError(f'expected an unannotated C-family type: {objc}')
    objc_outer = re.sub(r'<[^<>]*>', '', objc)
    if '(^)' not in objc and not ('*' in objc_outer or objc_outer in {'id', 'Class'} or objc in pointer_aliases):
        return objc
    if swift.endswith('!'):
        raise ValueError(f'cannot recover Clang qualifier from Swift IUO {swift}')
    nullable = swift.endswith('?') and (' -> ' not in swift or swift.startswith('(') and swift.endswith(')?'))
    qualifier = '_Nullable' if nullable else '_Nonnull'
    if '(^)' not in objc:
        if objc_outer.count('*') > 1:
            raise ValueError(f'unsupported multilevel pointer: {objc}')
        return f'{objc} {qualifier}'

    if nullable:
        swift = swift.removeprefix('(').removesuffix(')?')
    _, swift_end, swift_params = next(groups(swift))
    swift_result = swift[swift_end:].split(' -> ', 1)[1]
    (block_start, _, _), (_, _, params) = groups(objc)
    objc_result = annotate_type(objc[:block_start].strip(), swift_result, pointer_aliases)
    qualified_params = []
    for argument, swift_type in zip(split_top_level(params if params != 'void' else ''),
                                    split_top_level(swift_params), strict=True):
        match = re.fullmatch(r'(.*(?:\s|\*|>))([A-Za-z_]\w*)', argument)
        if match:
            kind, name = match.groups()
            argument = f'{annotate_type(kind.strip(), swift_type, pointer_aliases)} {name}'
        else:
            argument = annotate_type(argument, swift_type, pointer_aliases)
        qualified_params.append(argument)
    noescape = '__attribute__((noescape)) ' if parameter and not nullable and '@escaping' not in swift else ''
    return f'{noescape}{objc_result} (^ {qualifier})({", ".join(qualified_params) or "void"})'


def apply_availability(line, platform, owner_platform, sdk_version):
    intro = platform.get('introducedAt')
    deprecated = platform.get('deprecatedAt')
    if deprecated and tuple(map(int, deprecated.split('.'))) <= sdk_version:
        if not intro:
            raise ValueError(f'{line}: deprecated declaration has no introduction')
        if message := platform.get('message'):
            suffix = f'API_DEPRECATED({json.dumps(message)}, macos({intro}, {deprecated}))'
        else:
            suffix = f'__attribute__((availability(macos, introduced={intro}, deprecated={deprecated})))'
        return AVAILABILITY.sub('', line).removesuffix(';') + f' {suffix};'
    # The projector emits the owner introduction separately. DocC's 10.0
    # sentinel is immaterial on every supported deployment target.
    suffix = f' API_AVAILABLE(macos({intro}))' if intro not in {None, '10.0', owner_platform.get('introducedAt')} else ''
    return AVAILABILITY.sub('', line).removesuffix(';') + suffix + ';'


def annotate_signature(line, declaration, key, signature, pointer_aliases):
    positions = list(groups(declaration))
    if key.startswith('.'):
        match = re.search(r' (\w+)$', declaration)
        position = positions[0][1]
        objc_type = declaration[position:match.start()].strip()
        result = annotate_type(objc_type, signature[0], pointer_aliases)
        line = line[:position] + ' ' + result + line[match.start():]
    else:
        for index, ((start, end, objc_type), swift_type) in reversed(list(enumerate(zip(positions, signature, strict=True)))):
            annotated = annotate_type(objc_type, swift_type, pointer_aliases, parameter=index > 0)
            line = line[:start+1] + annotated + line[end-1:]
    return line


def annotate_member(line, key, optional, page, owner_platform, pointer_aliases, sdk_version):
    declaration = AVAILABILITY.sub('', line).removesuffix(';')
    compact = lambda text: re.sub(r'\s+', '', text).removesuffix(';')
    if compact(declaration) not in map(compact, declaration_texts(page, 'occ')):
        raise ValueError(f'no matching Objective-C declaration for {line}')
    swift = [value for value in declaration_texts(page, 'swift') if ' async' not in value]
    if not swift or any(('optional ' in variant) != optional for variant in swift):
        raise ValueError(f'no unambiguous Swift declaration for {line}')
    declarations = {
        annotate_signature(line, declaration, key, swift_signature(variant), pointer_aliases) for variant in swift
    }
    if len(declarations) != 1:
        raise ValueError(f'conflicting Swift declarations for {line}')
    return apply_availability(declarations.pop(), macos_platform(page), owner_platform, sdk_version)


def project(source, selection, cache, framework, pointer_aliases, owner_paths, sdk_version):
    projected = project_protocols(source, selection, complete=True)
    requirements = selected_rows(selection)
    for declaration, owner, body in PROTOCOL.findall(projected):
        path = owner_paths.get(owner, f'/documentation/{framework}/{owner.lower()}')
        page = get_page(cache, path)
        usr = f'c:objc(pl){owner}'
        if page['metadata'].get('externalID') != usr:
            raise ValueError(f'DocC page {path} is not protocol {owner}')
        child_paths = {
            info['url'] for item in page.get('topicSections', []) for identifier in item['identifiers']
            if (info := page['references'].get(identifier, {})).get('url', '').startswith(path + '/')
        }
        pages = {}
        for child in sorted(child_paths):
            child_page = get_page(cache, child)
            child_usr = child_page['metadata'].get('externalID', '')
            if child_usr.startswith(usr + '('):
                pages[child_usr] = child_page
        owner_platform = macos_platform(page)
        if owner_platform.get('deprecatedAt'):
            raise ValueError(f'unsupported protocol deprecation for {owner}')
        annotated = []
        for line in body.splitlines():
            if line.startswith(('@optional', '@required')):
                annotated.append(line)
                continue
            key = member_key(line)
            member = usr + f'({MEMBER_KIND[key[0]]})' + key[1:]
            try:
                annotated.append(annotate_member(line, key, '?' + key in requirements[owner], pages[member],
                                                 owner_platform, pointer_aliases, sdk_version))
            except (KeyError, ValueError) as error:
                raise ValueError(f'{owner} {key}: {error}') from error
        original = f'{declaration}\n{body}@end'
        replacement = '\n'.join([declaration, *annotated, '@end'])
        if original not in projected:
            raise ValueError(f'malformed projected protocol {owner}')
        projected = projected.replace(original, replacement, 1)
    return projected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('selection', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--framework', required=True)
    parser.add_argument('--sdk-version', required=True, type=lambda version: tuple(map(int, version.split('.'))))
    parser.add_argument('--pointer-alias', action='append', default=[])
    parser.add_argument('--owner-path', action='append', default=[], type=lambda value: value.split('=', 1))
    args = parser.parse_args()
    with sqlite3.connect(f'{args.cache.resolve().as_uri()}?mode=ro', uri=True) as cache:
        header = project(args.source.read_text(), args.selection.read_text(), cache, args.framework,
                         set(args.pointer_alias), dict(args.owner_path), args.sdk_version)
    args.output.write_text(header)


if __name__ == '__main__':
    main()
