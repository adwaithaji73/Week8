from io import BytesIO
import re
from pathlib import Path

from pypdf import PdfReader


class DocumentLoader:
    def load(self, filename: str, file_bytes: bytes, content_type: str | None = None) -> str:
        suffix = Path(filename or "").suffix.lower()

        if suffix == ".pdf" or content_type == "application/pdf":
            text = self._load_pdf(file_bytes)
        else:
            text = self._load_text(file_bytes)

        return self._normalize(text)

    def _load_pdf(self, file_bytes: bytes) -> str:
        reader = PdfReader(BytesIO(file_bytes))
        pages: list[str] = []

        for page in reader.pages:
            pages.append(page.extract_text() or "")

        return "\n".join(pages)

    def _load_text(self, file_bytes: bytes) -> str:
        for encoding in ("utf-8-sig", "utf-8", "latin-1"):
            try:
                return file_bytes.decode(encoding)
            except UnicodeDecodeError:
                continue
        return file_bytes.decode("utf-8", errors="ignore")

    @staticmethod
    def _normalize(text: str) -> str:
        text = text.replace("\r", "\n")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()