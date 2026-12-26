from collections.abc import Callable
from functools import lru_cache

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.language_models.chat_models import BaseChatModel
from pydantic import BaseModel

from customer_email_assistant.models import CustomerIssue, analysis_prompt, reply_prompt


class EmailResult(BaseModel):
    analysis: CustomerIssue
    reply: str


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


@lru_cache(maxsize=1)
def get_workflow() -> Callable[[str], EmailResult]:
    load_dotenv()
    model = init_chat_model(
        "gemini-2.5-flash-lite",
        model_provider="google_genai",
        temperature=0,
    )
    return build_workflow(model)
