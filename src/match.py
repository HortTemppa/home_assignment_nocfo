from difflib import SequenceMatcher
from dataclasses import asdict, dataclass
from typing import NamedTuple
from .models import Attachment, Transaction
from .map_args_to_model import map_find_attachment_args, map_find_transaction_args


@dataclass
class AttachmentScore:
    attachment: Attachment
    score: int


@dataclass
class TransactionScore:
    transaction: Transaction
    score: int


class NoComparableDates(Exception):
    def __init__(self):
        self.message = "There were no dates to compare"
        super().__init__(self.message)


def get_match_score(transaction: Transaction, attachment: Attachment) -> int:
    match_score = 0

    # all signals get the same weight if they are over their threshold values

    if abs(attachment.data.total_amount) == abs(transaction.amount):
        match_score += 1

    try:
        if get_min_date_difference(transaction, attachment) <= 1:
            match_score += 1
    except NoComparableDates:
        pass

    if transaction.contact:
        # check the contact string similarity to issuer/supplier
        if attachment.data.issuer:
            similarity = SequenceMatcher(
                None, transaction.contact, attachment.data.issuer).ratio()
            if similarity > 0.8:
                match_score += 1

        if attachment.data.supplier:
            similarity = SequenceMatcher(
                None, transaction.contact, attachment.data.supplier).ratio()
            if similarity > 0.8:
                match_score += 1

    return match_score


def get_min_date_difference(transaction: Transaction, attachment: Attachment) -> int:

    invoicing_date = attachment.data.invoicing_date
    due_date = attachment.data.invoicing_date
    receiving_date = attachment.data.invoicing_date

    if not invoicing_date and not due_date and not receiving_date:
        raise NoComparableDates

    if receiving_date and attachment.type == "receipt":
        return (transaction.date - attachment.data.receiving_date).days

    if invoicing_date and due_date:
        # pick the attachment date with minimum difference to transaction date
        return min((transaction.date - attachment.data.invoicing_date).days, (transaction.date - attachment.data.due_date).days)
    elif invoicing_date:
        return (transaction.date - attachment.data.invoicing_date).days

    return (transaction.date - attachment.data.due_date).days


@map_find_attachment_args
def find_attachment(
    transaction: Transaction,
    attachments: list[Attachment],
) -> Attachment | None:

    attachment_match_scores: list[AttachmentScore] = []

    for attachment in attachments:

        # If the reference exists and matches, it's a definite match
        if transaction.reference and attachment.data.reference and transaction.reference == attachment.data.reference:
            return asdict(attachment)

        attachment_match_score = get_match_score(transaction, attachment)

        attachment_match_scores.append(
            AttachmentScore(attachment, attachment_match_score))

    best_match = max(attachment_match_scores, key=lambda x: x.score)

    # score needs to be over 2, otherwise we get false positives
    if best_match.score >= 3:
        return asdict(best_match.attachment)

    return None


@map_find_transaction_args
def find_transaction(
    attachment: Attachment,
    transactions: list[Transaction],
) -> Transaction | None:

    transaction_match_scores: list[TransactionScore] = []

    for transaction in transactions:

        # If the reference exists and matches, it's a definite match
        if transaction.reference and attachment.data.reference and transaction.reference == attachment.data.reference:
            return asdict(transaction)

        transaction_match_score = get_match_score(transaction, attachment)

        transaction_match_scores.append(
            TransactionScore(transaction, transaction_match_score))

    best_match = max(transaction_match_scores, key=lambda x: x.score)

    if best_match.score > 2:
        return asdict(best_match.transaction)

    return None
