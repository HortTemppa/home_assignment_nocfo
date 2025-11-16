from datetime import date
from dataclasses import dataclass
from typing import Optional

@dataclass
class Transaction:
    id: int
    date: date
    amount: float
    contact: str
    reference: str


@dataclass
class AttachmentData:
    total_amount: float
    invoice_number: Optional[str] = None
    invoicing_date: Optional[date] = None
    receiving_date: Optional[date] = None
    due_date: Optional[date] = None
    recipient: Optional[str] = None
    reference: Optional[str] = None
    issuer: Optional[str] = None 
    supplier: Optional[str] = None
    

@dataclass
class Attachment:
    type: str
    id: int
    data: AttachmentData
