from collections.abc import Callable
from functools import lru_cache

from langchain.chat_models import init_chat_model
from langchain_core.language_models.chat_models import BaseChatModel

from customer_email_assistant.Schemas import CustomerIssue, EmailResult
from customer_email_assistant.config import get_settings
from customer_email_assistant.prompts import analysis_prompt, reply_prompt


def build_workflow(model: BaseChatModel) -> Callable[[str], EmailResult]:
    analysis_chain = analysis_prompt | model.with_structured_output(CustomerIssue)
    reply_chain = reply_prompt | model

    def process(customer_email: str) -> EmailResult:
        analysis = CustomerIssue.model_validate(
            analysis_chain.invoke({"customer_email": customer_email})
        )
        reply = reply_chain.invoke(
            {
                "customer_email": customer_email,
                "issue": analysis.issue,
                "priority": analysis.priority.value,
                "sentiment": analysis.sentiment,
            }
        )
        text = reply.text.strip()
        if not text:
            raise ValueError("The model returned an empty reply")
        return EmailResult(analysis=analysis, reply=text)

    return process


def create_model() -> BaseChatModel:
    settings = get_settings()
    return init_chat_model(
        settings.gemini_model,
        model_provider="google_genai",
        api_key=settings.require_google_api_key(),
        temperature=0,
    )


@lru_cache(maxsize=1)
def get_workflow() -> Callable[[str], EmailResult]:
    return build_workflow(create_model())
