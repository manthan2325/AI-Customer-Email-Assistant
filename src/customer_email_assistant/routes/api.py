import logging

from fastapi import APIRouter, HTTPException, status
from langchain_core.exceptions import ModelRateLimitError

from customer_email_assistant.config import ConfigurationError
from customer_email_assistant.Schemas import EmailRequest, EmailResult
from customer_email_assistant.service.email_service import get_workflow

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/emails", tags=["emails"])


@router.post("/process", response_model=EmailResult)
def process_email(request: EmailRequest) -> EmailResult:
    try:
        return get_workflow()(request.customer_email)
    except ConfigurationError as exc:
        logger.warning("Email assistant configuration: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The email assistant is not configured. Check server settings.",
        ) from exc
    except ModelRateLimitError as exc:
        logger.warning("Gemini rate limit reached")
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Gemini rate limit reached. Wait before retrying or check your API quota.",
        ) from exc
    except Exception as exc:
        logger.warning("Email processing failed (%s)", type(exc).__name__)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Could not process the email with the model provider.",
        ) from exc
