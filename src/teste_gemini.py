import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

chave = os.getenv("GEMINI_API_KEY")

if not chave:
    print("Erro: chave GEMINI_API_KEY não encontrada.")
else:
    print("Chave carregada com sucesso!")
