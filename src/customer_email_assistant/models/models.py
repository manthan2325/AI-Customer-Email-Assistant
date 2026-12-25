from pydantic import BaseModel, Field
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate

class Priority(str, Enum):
    LOW = "low"
    MEDIUM="medium"
    HIGH="high"

class CustomerIssue(BaseModel):

    issue: str = Field(description="The customer's main issue")

    order_id: str = Field(description="Customer's Order ID")

    priority: Priority = Field(description="Issue priority")

    sentiment: str = Field(
        description="Customer sentiment"
    )


analysis_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are customer support email analyst.

        Analyze Customer emails

        Identify:
        - Main issue
        - Priority
        - Customer sentiment
        """
    ),
    (
        "human",
        "{customer_email}"
    )
])


reply_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are a professional customer support assistant.

        Generate a polite and empathetic email reply.

        Consider the customer's issue, priority
        and sentiment.

        Do not claim that any action has been
        performed unless explicitly confirmed.
        """
    ),
    (
        "human",
        """
        Customer Email:
        {customer_email}

        Issue:
        {issue}

        Priority:
        {priority}

        Sentiment:
        {sentiment}

        Generate an appropriate email response.
        """
    )
])