from typing import Annotated

from pydantic import BaseModel, StringConstraints

from .schema import CustomerIssue


class EmailRequest(BaseModel):
    customer_email: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20_000)
    ]


class EmailResult(BaseModel):
    analysis: CustomerIssue
    reply: str
