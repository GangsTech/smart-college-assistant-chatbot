from openai import OpenAI
import os

client = OpenAI(api_key="your_api_key_here")

def chat_with_ai(messages):
    response = client.chat.completions.create(
        model="gpt-4o-mini",   # fast + cheap
        messages=messages,
        temperature=0.7
    )

    return response.choices[0].message.content