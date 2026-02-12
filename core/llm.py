from openai import OpenAI
from config.setting import OPENROUTER_API_KEY

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)


def ask_gemini(context: str, question: str, history: list) -> str:
    # Prepare messages for the LLM
    # We use "system" role for instructions and context (best practice)

    messages = [
        {
            "role": "system",
            "content": f"You are an AI assistant answering questions from a PDF. \n\nRules:\n- Answer strictly from the context provided below.\n- If the answer is not in the context, say 'I don't know'.\n\nContext:\n{context}",
        }
    ]

    # Add conversation history
    # Streamlit stores history as list of tuples (role, message)
    # We need to convert it to [{"role": "user/assistant", "content": "..."}]
    for role, content in history:
        # OpenAI expects 'user', 'assistant', 'system'. Streamlit uses 'user', 'assistant'.
        # Ensure role matches.
        if role in ["user", "assistant"]:
            messages.append({"role": role, "content": content})

    # Add the current user question
    messages.append({"role": "user", "content": question})

    response = client.chat.completions.create(
        model="google/gemini-2.0-flash-001",  # Using Gemini 2.0 Flash via OpenRouter
        messages=messages,
        temperature=0.2,  # Low temperature for factual answers
    )

    return response.choices[0].message.content

