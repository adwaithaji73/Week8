from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class DocumentType(str, Enum):
    INVOICE = "INVOICE"
    RECEIPT = "RECEIPT"
    CONTRACT = "CONTRACT"
    REPORT = "REPORT"
    OTHER = "OTHER"


class ClassificationResult(BaseModel):
    document_type: DocumentType
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    reason: str = ""


class InvoiceLineItem(BaseModel):
    description: str = ""
    quantity: str = ""
    unit_price: str = ""
    amount: str = ""


class InvoiceData(BaseModel):
    invoice_number: str = ""
    vendor_name: str = ""
    invoice_date: str = ""
    due_date: str = ""
    currency: str = ""
    subtotal: str = ""
    tax: str = ""
    total: str = ""
    line_items: list[InvoiceLineItem] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class ReceiptData(BaseModel):
    merchant_name: str = ""
    receipt_number: str = ""
    receipt_date: str = ""
    total: str = ""
    payment_method: str = ""
    items: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class ContractData(BaseModel):
    contract_title: str = ""
    parties: list[str] = Field(default_factory=list)
    effective_date: str = ""
    expiry_date: str = ""
    governing_law: str = ""
    obligations: list[str] = Field(default_factory=list)
    summary: str = ""


class ReportData(BaseModel):
    title: str = ""
    author: str = ""
    report_date: str = ""
    summary: str = ""
    key_findings: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)


class OtherData(BaseModel):
    summary: str = ""
    key_points: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


EXTRACTION_MODEL_MAP: dict[DocumentType, type[BaseModel]] = {
    DocumentType.INVOICE: InvoiceData,
    DocumentType.RECEIPT: ReceiptData,
    DocumentType.CONTRACT: ContractData,
    DocumentType.REPORT: ReportData,
    DocumentType.OTHER: OtherData,
}


class TurnStats(BaseModel):
    turn_name: str
    input_tokens: int = 0
    output_tokens: int = 0
    inference_time_seconds: float = 0.0
    attempts: int = 1
    status: str = "success"


class TokenStats(BaseModel):
    total_input_tokens: int = 0
    total_output_tokens: int = 0
    total_inference_time_seconds: float = 0.0
    turns: list[TurnStats] = Field(default_factory=list)


class AnalysisResponse(BaseModel):
    filename: str
    document_type: DocumentType
    classification: ClassificationResult
    extraction: dict[str, Any] = Field(default_factory=dict)
    token_stats: TokenStats
    status: str = "success"
    message: str = ""