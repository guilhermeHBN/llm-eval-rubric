import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

if not os.getenv("GEMINI_API_KEY"):
    raise SystemExit("Chave ausente: preencha GEMINI_API_KEY no arquivo .env")

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Responda em português do Brasil, em no máximo 3 frases. O que é periodontite?",
)

print(response.text)
