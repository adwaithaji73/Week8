from app.client import OllamaClient
from app.config import Settings, get_settings
from app.loaders import DocumentLoader
from app.models import (
    AnalysisResponse,
    ClassificationResult,
    DocumentType,
    EXTRACTION_MODEL_MAP,
    TokenStats,
    TurnStats,
)
from app.parsers import StructuredOutputParser
from app.prompts import build_classification_prompt, build_extraction_prompt
from app.utils import count_tokens
from app.config import get_settings
from app.client import OllamaClient
from app.loaders import DocumentLoader
from app.parsers import StructuredOutputParser
from app.models import ClassificationResult, DocumentType, EXTRACTION_MODEL_MAP, AnalysisResponse, TurnStats, TokenStats
from app.prompts import build_classification_prompt, build_extraction_prompt
from app.utils import count_tokens
from app.config import Settings, get_settings
from app.client import OllamaClient
from app.loaders import DocumentLoader
from app.parsers import StructuredOutputParser
from app.models import AnalysisResponse, ClassificationResult, DocumentType, EXTRACTION_MODEL_MAP, TurnStats


class DocumentOrchestrator:
    def __init__(
        self,
        settings: Settings | None = None,
        loader: DocumentLoader | None = None,
        client: OllamaClient | None = None,
        parser: StructuredOutputParser | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.loader = loader or DocumentLoader()
        self.client = client or OllamaClient(settings=self.settings)
        self.parser = parser or StructuredOutputParser()

    def _run_turn(self, turn_name: str, prompt: str, parse_fn, fallback_factory):
        turn_stats: list[TurnStats] = []
        last_error: str = ""

        for attempt in range(1, self.settings.max_retries + 1):
            llm_result = self.client.generate(prompt)

            try:
                parsed = parse_fn(llm_result.content)
                turn_stats.append(
                    TurnStats(
                        turn_name=turn_name,
                        input_tokens=llm_result.input_tokens,
                        output_tokens=llm_result.output_tokens,
                        inference_time_seconds=llm_result.inference_time_seconds,
                        attempts=attempt,
                        status="success",
                    )
                )
                return parsed, turn_stats, ""
            except Exception as exc:
                last_error = str(exc)
                turn_stats.append(
                    TurnStats(
                        turn_name=turn_name,
                        input_tokens=llm_result.input_tokens,
                        output_tokens=llm_result.output_tokens,
                        inference_time_seconds=llm_result.inference_time_seconds,
                        attempts=attempt,
                        status=f"attempt_{attempt}_failed",
                    )
                )

        return fallback_factory(last_error), turn_stats, last_error

    def process(self, filename: str, file_bytes: bytes, content_type: str | None = None) -> AnalysisResponse:
        document_text = self.loader.load(filename=filename, file_bytes=file_bytes, content_type=content_type)
        if not document_text.strip():
            raise ValueError("No readable text could be extracted from the uploaded file.")

        classification_prompt = build_classification_prompt(document_text)

        classification, classify_turns, classify_error = self._run_turn(
            turn_name="classify",
            prompt=classification_prompt,
            parse_fn=self.parser.parse_classification,
            fallback_factory=lambda err: ClassificationResult(
                document_type=DocumentType.OTHER,
                confidence=0.0,
                reason=f"Classification failed after retries. Falling back to OTHER. Error: {err}",
            ),
        )

        extraction_prompt = build_extraction_prompt(classification.document_type, document_text)

        extraction, extract_turns, extract_error = self._run_turn(
            turn_name="extract",
            prompt=extraction_prompt,
            parse_fn=lambda raw: self.parser.parse_extraction(classification.document_type, raw),
            fallback_factory=lambda err: EXTRACTION_MODEL_MAP[classification.document_type](),
        )

        token_stats = TokenStats(
            total_input_tokens=sum(t.input_tokens for t in classify_turns + extract_turns),
            total_output_tokens=sum(t.output_tokens for t in classify_turns + extract_turns),
            total_inference_time_seconds=round(
                sum(t.inference_time_seconds for t in classify_turns + extract_turns), 4
            ),
            turns=classify_turns + extract_turns,
        )

        status = "success"
        message = ""

        if classify_error or extract_error:
            status = "completed_with_warnings"
            message = " | ".join([msg for msg in [classify_error, extract_error] if msg])

        return AnalysisResponse(
            filename=filename,
            document_type=classification.document_type,
            classification=classification,
            extraction=extraction.model_dump(),
            token_stats=token_stats,
            status=status,
            message=message,
        )