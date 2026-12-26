from langchain_core.prompts import ChatPromptTemplate



prompt  = """
you are a customer support assistant

Analyze the following customer email.

Extract:
1. Customer Issue 
2. Order ID
3. Priority
4. Sentiment

Customer Email:
I ordered a laptop 5 days ago,
but haven't received it.

Order ID: ORD12345
"""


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
