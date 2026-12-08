"""Structural contract tests; pack/evidence verification belongs to the pipeline."""
import copy
import json
from pathlib import Path
import unittest
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = json.loads((ROOT / 'docs/schemas/osera-promotion-verdict-0.1.0.schema.json').read_text())
EXAMPLE = json.loads((ROOT / 'docs/assets/examples/promotion-verdict.json').read_text())

class PromotionVerdictSchemaTest(unittest.TestCase):
    def setUp(self):
        self.record = copy.deepcopy(EXAMPLE)
        self.validator = Draft202012Validator(SCHEMA, format_checker=FormatChecker())

    def test_schema_and_pending_example(self):
        Draft202012Validator.check_schema(SCHEMA)
        self.validator.validate(self.record)

    def test_unresolved_blocking_checks_cannot_promote(self):
        self.record['decision'] = 'promote'
        for status in ['warn', 'fail', 'not-tested', 'manual-evidence-required']:
            with self.subTest(status=status):
                self.record['checks'][0]['status'] = status
                self.assertFalse(self.validator.is_valid(self.record))
        self.record['checks'][0]['status'] = 'pass'
        self.validator.validate(self.record)

    def test_observe_failure_does_not_become_blocking(self):
        self.record['decision'] = 'promote'
        self.record['checks'][0].update(blocking=False, status='fail')
        self.validator.validate(self.record)

    def test_not_applicable_requires_rationale_and_evidence(self):
        check = self.record['checks'][0]
        check['status'] = 'not-applicable'
        self.assertFalse(self.validator.is_valid(self.record))
        check['evidence'] = [{'uri':'https://example.invalid/rationale','sha256':'c'*64}]
        self.validator.validate(self.record)
        del check['rationale']
        self.assertFalse(self.validator.is_valid(self.record))

    def test_missing_identity_and_invalid_digests(self):
        for field in ['subjects', 'pack', 'evaluator', 'source', 'checks', 'transaction_checks']:
            invalid = copy.deepcopy(self.record)
            del invalid[field]
            self.assertFalse(self.validator.is_valid(invalid))
        for digest in ['a'*63, 'a'*65, 'a'*64+'\n', 'g'*64, 'A'*64]:
            self.record['subjects'][0]['sha256'] = digest
            self.assertFalse(self.validator.is_valid(self.record))

    def test_unknown_schema_and_blank_identity(self):
        self.record['schema_version'] = '99.0.0'
        self.assertFalse(self.validator.is_valid(self.record))
        self.record['schema_version'] = '0.1.0'
        self.record['evaluation_id'] = '  '
        self.assertFalse(self.validator.is_valid(self.record))

if __name__ == '__main__':
    unittest.main()
