from dataclasses import dataclass
from functools import wraps
from .models import Attachment, AttachmentData, Transaction
from typing import Callable
from datetime import datetime


def normalize_reference_string(ref: str | None):
    return ref.strip("0 ").replace(" ", "") if ref else None


def parse_date(value: str | None):
    return datetime.fromisoformat(value) if value else None


def map_attachment(attachment: dict):
    data = attachment['data']
    return Attachment(
        type=attachment['type'],
        id=attachment['id'],
        data=AttachmentData(
            invoice_number=data.get('invoice_number'),
            invoicing_date=parse_date(data.get('invoicing_date')),
            receiving_date=parse_date(data.get('receiving_date')),
            due_date=parse_date(data.get('due_date')),
            issuer=data.get('issuer'),
            supplier=data.get('supplier'),
            recipient=data.get('recipient'),
            total_amount=data.get('total_amount'),
            reference=normalize_reference_string(
                data.get('reference'))
        )
    )


def map_transaction(transaction: dict):

    return Transaction(
        id=transaction["id"],
        date=datetime.fromisoformat(transaction["date"]),
        amount=transaction["amount"],
        contact=transaction["contact"],
        reference=normalize_reference_string(
            transaction.get("reference"))

    )


def map_find_attachment_args(func: Callable[dict, dict]):

    @wraps(func)
    def wrapper(*args):
        transaction_dict = args[0]
        transaction_mapped = map_transaction(transaction_dict)
        attachment_dict_list = args[1]

        attachment_mapped_list: list[Attachment] = []

        for attachment in attachment_dict_list:

            # normalize and parse fields for easy processing later

            attachment_mapped = map_attachment(attachment)
            attachment_mapped_list.append(attachment_mapped)

        return func(transaction_mapped, attachment_mapped_list)

    return wrapper


def map_find_transaction_args(func: Callable):
    @ wraps(func)
    def wrapper(attachment_dict, transaction_dict_list):

        attachment_mapped = map_attachment(attachment_dict)
        transaction_mapped_list: list[Transaction] = []

        for transaction in transaction_dict_list:
            transaction_mapped_list.append(map_transaction(transaction)
                                           )

        return func(attachment_mapped, transaction_mapped_list)

    return wrapper
