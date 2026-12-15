"""Create model clients for live runs. Every call is reported to playground.runs."""

from typing import Any

from anthropic import Anthropic
from langchain.chat_models import init_chat_model
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.language_models import BaseChatModel
from langchain_core.outputs import LLMResult
from langchain_core.runnables import Runnable
from pydantic import BaseModel

from playground.config import settings
from playground.runs import note_model_call


class MeteredClient:
    """The Anthropic client, reduced to `client.messages.create(...)`."""

    def __init__(self, client: Anthropic) -> None:
        self._client = client
        self.messages = self

    def create(self, **request: Any) -> Any:
        response = self._client.messages.create(**request)
        note_model_call(response.usage.input_tokens, response.usage.output_tokens)
        return response


def make_client() -> MeteredClient:
    """Return the Anthropic client that labs 01 to 03 use.

    Without a key in .env, the SDK looks for its own credentials, such as an
    `ant auth login` profile.
    """
    key = settings.anthropic_api_key
    return MeteredClient(Anthropic(api_key=key.get_secret_value()) if key else Anthropic())


class _Meter(BaseCallbackHandler):
    def on_llm_end(self, response: LLMResult, **kwargs: Any) -> None:
        usage = getattr(response.generations[0][0].message, "usage_metadata", None) or {}
        note_model_call(usage.get("input_tokens", 0), usage.get("output_tokens", 0))


def make_model() -> BaseChatModel:
    """Return the LangChain chat model that labs from 04 on use."""
    options: dict[str, Any] = {"callbacks": [_Meter()]}
    if settings.playground_provider == "anthropic":
        options["max_tokens"] = 16000
        if settings.anthropic_api_key:
            options["api_key"] = settings.anthropic_api_key
    return init_chat_model(
        settings.playground_model, model_provider=settings.playground_provider, **options
    )


def structured[T: BaseModel](model: BaseChatModel, schema: type[T]) -> Runnable[Any, T]:
    """Return a model that replies with an instance of `schema` instead of text."""
    return model.with_structured_output(schema, method="json_schema")
