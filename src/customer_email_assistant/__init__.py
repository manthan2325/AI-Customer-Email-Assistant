"""Customer email analysis and reply drafting."""


def main() -> None:
    import uvicorn

    from .config import ConfigurationError, get_settings

    try:
        settings = get_settings()
    except ConfigurationError as exc:
        raise SystemExit(str(exc)) from exc
    uvicorn.run(
        "customer_email_assistant.main:app",
        host=settings.host,
        port=settings.port,
    )
