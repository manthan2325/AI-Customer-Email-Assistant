from pydantic import BaseModel, Field
from enum import Enum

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


