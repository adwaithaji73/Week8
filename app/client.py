from dataclasses import dataclass
import time

from langchain_ollama import ChatOllama

from app.config import Settings, get_settings
from app.utils import count_tokens


@dataclass
class LLMResult:
    content: str
    input_tokens: int
    output_tokens: int
    inference_time_seconds: float
    model_name: str


class OllamaClient:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.llm = ChatOllama(
            model=self.settings.ollama_model,
            base_url=self.settings.ollama_base_url,
            temperature=self.settings.ollama_temperature,
        )

    def generate(self, prompt: str) -> LLMResult:
        start = time.perf_counter()
        response = self.llm.invoke(prompt)
        elapsed = time.perf_counter() - start

        content = getattr(response, "content", str(response))

        return LLMResult(
            content=content,
            input_tokens=count_tokens(prompt, self.settings.token_encoding),
            output_tokens=count_tokens(content, self.settings.token_encoding),
            inference_time_seconds=round(elapsed, 4),
            model_name=self.settings.ollama_model,
        )