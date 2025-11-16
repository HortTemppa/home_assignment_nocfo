from dataclasses import dataclass
from functools import wraps
from .models import Attachment, AttachmentData, Transaction
from typing import Callable
from datetime import datetime


def normalize_reference_string(ref: str):
    return ref.strip("0 ").replace(" ", "")


def map_find_attachment_args(func: Callable[dict, dict]):

    @wraps(func)
    def wrapper(*args):
        transaction_dict = args[0]
        transaction_mapped = Transaction(
            id=transaction_dict["id"],
            date=datetime.fromisoformat(transaction_dict["date"]),
            amount=transaction_dict["amount"],
            contact=transaction_dict["contact"],
            reference=normalize_reference_string(
                transaction_dict["reference"]) if transaction_dict["reference"] else None

        )

        attachment_dict_list = args[1]

        attachment_mapped_list: list[Attachment] = []

        for attachment in attachment_dict_list:

            attachment_data = attachment['data']

            # normalize and transform fields to be easily compared in the main comparison function

            invoice_number = attachment_data['invoice_number'] if 'invoice_number' in attachment_data else None

            invoicing_date = datetime.fromisoformat(
                attachment_data['invoicing_date']) if 'invoicing_date' in attachment_data else None

            due_date = datetime.fromisoformat(
                attachment_data['due_date']) if 'due_date' in attachment_data else None

            issuer = attachment_data['issuer'] if 'issuer' in attachment_data else None

            supplier = attachment_data['supplier'] if 'supplier' in attachment_data else None

            recipient = attachment_data['recipient'] if 'recipient' in attachment_data else None

            total_amount = attachment_data['total_amount']

            reference = normalize_reference_string(
                attachment_data['reference']) if attachment_data['reference'] else None

            attachment_mapped = Attachment(
                type=attachment['type'],
                id=attachment['id'],
                data=AttachmentData(
                    invoice_number=invoice_number,
                    invoicing_date=invoicing_date,
                    due_date=due_date,
                    issuer=issuer,
                    recipient=recipient,
                    total_amount=total_amount,
                    reference=reference)
            )

            attachment_mapped_list.append(attachment_mapped)

        return func(transaction_mapped, attachment_mapped_list)

    return wrapper
