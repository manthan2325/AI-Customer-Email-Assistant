# Customer Email Assistant

A notebook-based customer support assistant that analyzes an incoming email, extracts the issue, order ID, priority, and sentiment into a Pydantic model, then drafts a customer-facing reply.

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

Create a `.env` file in the project root:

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

## Project Structure

```text
src/customer_email_assistant/
├── main.ipynb          # Interactive workflow
├── models/             # Pydantic schema and LangChain prompt templates
├── prompts/            # Example prompt
└── retry/              # Validation retry helper
```

The package exposes its main helpers through these imports:

```python
from customer_email_assistant.models import (
    CustomerIssue,
    Priority,
    analysis_prompt,
    reply_prompt,
)
from customer_email_assistant.prompts import prompt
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
