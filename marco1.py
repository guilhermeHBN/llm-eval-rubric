import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
response = client.chat.completions.create(
    model="gpt-4o-mini",
    temperature=0,
    messages=[
        {
            "role": "system",
            "content": "Responda em português do brasil, em  no maximo 3 frases.",
        },
        {"role": "user", "content": "Oque é periodontite?"},
    ],
)
print(response.choices[0].message.content)
