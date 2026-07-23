from app.models import DocumentType


def build_classification_prompt(document_text: str) -> str:
    return f"""
You are a strict document classifier.

Classify the document into exactly one of these labels:
INVOICE, RECEIPT, CONTRACT, REPORT, OTHER

Rules:
- Return only valid JSON.
- Do not add markdown fences.
- Do not explain outside JSON.
- Choose OTHER if uncertain.
- Use uppercase labels only.

JSON shape:
{{
  "document_type": "INVOICE",
  "confidence": 0.95,
  "reason": "brief explanation"
}}

Document text:
{document_text}
""".strip()


SCHEMA_HINTS: dict[DocumentType, str] = {
    DocumentType.INVOICE: """
Return JSON with keys:
- invoice_number
- vendor_name
- invoice_date
- due_date
- currency
- subtotal
- tax
- total
- line_items (array of objects with description, quantity, unit_price, amount)
- notes (array of strings)
""",
    DocumentType.RECEIPT: """
Return JSON with keys:
- merchant_name
- receipt_number
- receipt_date
- total
- payment_method
- items (array of strings)
- notes (array of strings)
""",
    DocumentType.CONTRACT: """
Return JSON with keys:
- contract_title
- parties (array of strings)
- effective_date
- expiry_date
- governing_law
- obligations (array of strings)
- summary
""",
    DocumentType.REPORT: """
Return JSON with keys:
- title
- author
- report_date
- summary
- key_findings (array of strings)
- recommendations (array of strings)
""",
    DocumentType.OTHER: """
Return JSON with keys:
- summary
- key_points (array of strings)
- notes (array of strings)
""",
}


def build_extraction_prompt(document_type: DocumentType, document_text: str) -> str:
    schema_hint = SCHEMA_HINTS[document_type]
    return f"""
You are a careful extraction agent.

The document was classified as: {document_type.value}

Rules:
- Use only the information visible in the document.
- Do not hallucinate missing values.
- Return only valid JSON.
- Do not add markdown fences.
- Do not explain outside JSON.

{schema_hint}

Document text:
{document_text}
""".strip()