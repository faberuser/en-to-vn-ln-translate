from typing import Protocol, Optional


class LLMClient(Protocol):
    def generate(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.4,
        max_output_tokens: int = 16384,
    ) -> str:
        ...
