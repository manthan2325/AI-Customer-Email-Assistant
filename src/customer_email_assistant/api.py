import logging
from typing import Annotated

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, StringConstraints

from customer_email_assistant.workflow import EmailResult, get_workflow

logger = logging.getLogger(__name__)
app = FastAPI(title="Customer Email Assistant")


class EmailRequest(BaseModel):
    customer_email: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20_000)
    ]


@app.post("/emails/process", response_model=EmailResult)
def process_email(request: EmailRequest) -> EmailResult:
    try:
        return get_workflow()(request.customer_email)
    except Exception as exc:
        logger.warning("Email processing failed (%s)", type(exc).__name__)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Could not process the email with the model provider.",
        ) from exc
