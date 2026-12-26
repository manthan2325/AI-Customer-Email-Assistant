# Customer Email Assistant

A customer support assistant available through a notebook and a FastAPI endpoint that analyzes an incoming email, extracts the issue, order ID, priority, and sentiment into a Pydantic model, then drafts a customer-facing reply.

The current analysis and reply chains use Gemini through LangChain. The notebook also initializes NVIDIA Nemotron for optional direct model calls.

## Requirements

- Python 3.14 or newer
- [uv](https://docs.astral.sh/uv/)
- A Google AI API key for the Gemini workflow
- An NVIDIA API key if you want to call the Nemotron model

## Setup

From the project root, install the dependencies:

```bash
uv sync
```

Copy `.env.example` to `.env` in the project root and fill in your key:

```dotenv
GOOGLE_API_KEY=your_google_api_key
NVIDIA_API_KEY=your_nvidia_api_key
```

The notebook loads these values with `python-dotenv`. Keep `.env` private; it is excluded from Git. `NVIDIA_API_KEY` is only needed when making requests through the NVIDIA endpoint.

## Run the Notebook

Open [`src/customer_email_assistant/main.ipynb`](src/customer_email_assistant/main.ipynb) in VS Code. Select the project's `.venv` Python kernel, then run the cells from top to bottom. The first cell enables automatic reloading of the project's Python modules and loads environment variables.

The final cells run `customer_email_assistant(customer_email)` and return:

- `analysis`: a validated `CustomerIssue` containing issue, order ID, priority, and sentiment
- `reply`: a generated email response

## Run the FastAPI gateway

With `GOOGLE_API_KEY` configured, start the local server:

```bash
uv run customer-email-assistant
```

The CLI uses `APP_HOST` and `APP_PORT` (defaults: `127.0.0.1:8000`).
`GEMINI_MODEL` selects the model. Restart after updating settings.

Open http://127.0.0.1:8000/docs or submit a plain-text email in a JSON request:

```bash
curl -X POST http://127.0.0.1:8000/emails/process \
  -H 'Content-Type: application/json' \
  --data '{"customer_email":"My laptop order ORD12345 has not arrived."}'
```

The endpoint returns HTTP 200 with `analysis` and a `reply` draft. Email text
must contain 1–20,000 characters after trimming. Invalid requests get HTTP
422, Gemini rate limits get HTTP 429, missing configuration gets HTTP 503,
and other model-processing failures get HTTP 502. The gateway sends the text to
Gemini for processing and returns the draft for review. It does not send email
to a recipient. The server binds to localhost by default.

## Project Structure

```text
src/customer_email_assistant/
├── main.py                 # FastAPI app and router registration
├── routes/api.py           # POST /emails/process and HTTP error mapping
├── service/email_service.py # Gemini analysis and reply workflow
├── config/config.py        # Environment configuration
├── Schemas/                # Request, response, and analysis models
├── prompts/                # LangChain prompt templates and example
├── retry/                  # Notebook validation retry helper
└── main.ipynb              # Interactive examples using the shared service
```

The route validates input, calls the email service, and returns its analysis
and reply draft. The notebook imports the same service.

The package exposes its main helpers through these imports:

```python
from customer_email_assistant.Schemas import CustomerIssue, Priority
from customer_email_assistant.prompts import analysis_prompt, prompt, reply_prompt
from customer_email_assistant.retry import generate_valid_output
```

## Models

The notebook initializes Gemini and Nemotron separately:

```python
from langchain.chat_models import init_chat_model
from langchain_nvidia_ai_endpoints import ChatNVIDIA

gemini_model = init_chat_model(
    "gemini-2.5-flash-lite",
    model_provider="google_genai",
    temperature=0,
)

nemotron_model = ChatNVIDIA(
    model="nvidia/nemotron-3-ultra-550b-a55b",
    temperature=0,
)
```

The notebook's structured extraction currently uses Gemini via `with_structured_output(CustomerIssue)`. Nemotron Ultra is initialized for optional direct calls; the NVIDIA API Catalog controls whether its hosted endpoint is available to your account.
