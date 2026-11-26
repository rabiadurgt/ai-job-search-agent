
"""Local LLM service powered by Ollama."""

import ollama

from job_search_agent.core.exceptions import ApplicationError


class OllamaService:
    """Handles communication with a local Ollama model."""

    def __init__(
        self,
        model: str = "qwen2.5:7b-instruct",
    ) -> None:
        self.model = model
        self.client = ollama.Client()

    def generate_response(self, prompt: str) -> str:
        """Generate a response using the configured local model."""

        if not prompt.strip():
            raise ApplicationError("Prompt cannot be empty.")

        try:
            response = self.client.generate(
                model=self.model,
                prompt=prompt,
            )

            result = response.response.strip()

            if not result:
                raise ApplicationError(
                    "The language model returned an empty response."
                )

            return result

        except ApplicationError:
            raise
        except Exception as exc:
            raise ApplicationError(
                f"Failed to generate response with Ollama: {exc}"
            ) from exc
