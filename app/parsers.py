import json

from pydantic import BaseModel

from app.models import (
    ClassificationResult,
    ContractData,
    DocumentType,
    InvoiceData,
    OtherData,
    ReceiptData,
    ReportData,
)
from app.utils import safe_json_loads


class StructuredOutputParser:
    def parse_classification(self, raw_text: str) -> ClassificationResult:
        data = safe_json_loads(raw_text)

        doc_type = str(data.get("document_type", "OTHER")).upper().strip()
        if doc_type not in DocumentType.__members__:
            doc_type = "OTHER"

        data["document_type"] = doc_type
        return ClassificationResult.model_validate(data)

    def parse_extraction(self, document_type: DocumentType, raw_text: str) -> BaseModel:
        model_map: dict[DocumentType, type[BaseModel]] = {
            DocumentType.INVOICE: InvoiceData,
            DocumentType.RECEIPT: ReceiptData,
            DocumentType.CONTRACT: ContractData,
            DocumentType.REPORT: ReportData,
            DocumentType.OTHER: OtherData,
        }

        data = safe_json_loads(raw_text)
        return model_map[document_type].model_validate(data)