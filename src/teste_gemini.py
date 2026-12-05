import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

chave = os.getenv("GEMINI_API_KEY")

if not chave:
    print("Erro: chave de API não encontrada.")

else:
    cliente = genai.Client(api_key=chave)

    resposta = cliente.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Explique em uma frase o que é inteligência artificial."
    )

    print("\nResposta do Gemini:")
    print(resposta.text)
