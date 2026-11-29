import unittest

from frameworks.generate_docc_protocol_contracts import annotate_member


def page(objc, *swift):
    return {
        'metadata': {},
        'primaryContentSections': [{
            'kind': 'declarations',
            'declarations': [
                {'languages': [language], 'tokens': [{'text': text}]}
                for language, text in [('occ', objc), *(('swift', variant) for variant in swift)]
            ],
        }],
    }


class DocCProtocolContractsTest(unittest.TestCase):
    def test_qualifies_result_block_and_its_argument(self):
        objc = '- (NSString *) copyWithCheck:(BOOL (^)(NSObject *object)) check;'
        swift = 'optional func copy(check: (NSObject?) -> Bool) -> String?'
        result = annotate_member(objc, '-copyWithCheck:', True, page(objc, swift), {}, set(), (26, 5))
        self.assertEqual(result, '- (NSString * _Nullable) copyWithCheck:'
                         '(__attribute__((noescape)) BOOL (^ _Nonnull)(NSObject * _Nullable object)) check;')

    def test_preserves_nullable_escaping_block_with_no_arguments(self):
        objc = '- (void) run:(void (^)()) completion;'
        swift = 'func run(_ completion: (@Sendable () -> Void)? = nil)'
        result = annotate_member(objc, '-run:', False, page(objc, swift), {}, set(), (26, 5))
        self.assertEqual(result, '- (void) run:(void (^ _Nullable)(void)) completion;')

    def test_rejects_disagreement_on_requirement_kind(self):
        objc = '- (void) reset;'
        swift = 'func reset()'
        with self.assertRaisesRegex(ValueError, 'no unambiguous Swift declaration'):
            annotate_member(objc, '-reset', True, page(objc, swift), {}, set(), (26, 5))

    def test_accepts_swift_variants_that_render_the_same_objc_signature(self):
        objc = '- (void) handlePortMessage:(NSPortMessage *) message;'
        variants = page(objc, 'optional func handle(_ message: NSPortMessage)',
                        'optional func handle(_ message: PortMessage)')
        result = annotate_member(objc, '-handlePortMessage:', True, variants, {}, set(), (26, 5))
        self.assertEqual(result, '- (void) handlePortMessage:(NSPortMessage * _Nonnull) message;')

    def test_rejects_swift_variants_that_disagree_on_nullability(self):
        objc = '- (void) handlePortMessage:(NSPortMessage *) message;'
        variants = page(objc, 'optional func handle(_ message: NSPortMessage)',
                        'optional func handle(_ message: PortMessage?)')
        with self.assertRaisesRegex(ValueError, 'conflicting Swift declarations'):
            annotate_member(objc, '-handlePortMessage:', True, variants, {}, set(), (26, 5))

    def test_preserves_nullable_class_result(self):
        objc = '- (Class) resolveClass;'
        result = annotate_member(objc, '-resolveClass', True,
                                 page(objc, 'optional func resolveClass() -> AnyClass?'), {}, set(), (26, 5))
        self.assertEqual(result, '- (Class _Nullable) resolveClass;')
