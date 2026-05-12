from openai import OpenAI
import json
from typing import Any, Literal
import os

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def call_claude_structured(
    messages: list,
    system: str,
    model: str = "gpt-4o-mini",
) -> dict:
    """
    Call OpenAI with structured output using JSON mode
    """
    response = client.chat.completions.create(
        model=model,
        max_tokens=1024,
        messages=[
            {"role": "system", "content": system},
            *messages
        ]
    )
    
    # Extract text from response
    text = response.choices[0].message.content
    
    # Try to parse as JSON
    try:
        # Find JSON in the response
        start = text.find('{')
        end = text.rfind('}') + 1
        if start != -1 and end > start:
            json_str = text[start:end]
            return json.loads(json_str)
    except:
        pass
    
    return {"raw_response": text}


def call_claude_text(
    messages: list,
    system: str,
    model: str = "gpt-4o-mini",
) -> str:
    """
    Call OpenAI and get plain text response
    """
    response = client.chat.completions.create(
        model=model,
        max_tokens=1024,
        messages=[
            {"role": "system", "content": system},
            *messages
        ]
    )
    
    return response.choices[0].message.content
