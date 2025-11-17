import unittest
from dataclasses import dataclass
from src.match import get_match_score
from src.models import Attachment, AttachmentData, Transaction
from src.map_args_to_model import map_attachment, map_transaction
import json


@dataclass
class MatchScoreCase:
    attachment: Attachment
    transaction: Transaction
    expected_score: int


class TestMatchScoring(unittest.TestCase):

    def setUp(self):

        with open('src/tests/test_data/cases.json', 'r') as test_data_file:
            test_data = json.load(test_data_file)

        self.mapped_test_cases: list[MatchScoreCase] = []

        for case in test_data:
            mapped_test_case = MatchScoreCase(
                attachment=map_attachment(case.get("attachment")),
                transaction=map_transaction(case.get("transaction")),
                expected_score=case.get("expected_score")
            )
            self.mapped_test_cases.append(mapped_test_case)

    def test_match_scoring(self):
        for case in self.mapped_test_cases:
            with self.subTest(att_id=case.attachment.id):
                self.assertEqual(get_match_score(
                    case.transaction, case.attachment), case.expected_score)
                print(f"Transaction {case.transaction.id} and Attachment {case.attachment.id} matched score {case.expected_score}")
