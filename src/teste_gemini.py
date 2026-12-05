import os
from dotenv import load_dotenv
from google import genai

# Carrega as variáveis do arquivo .env
load_dotenv()

# Obtém a chave de API
chave = os.getenv("GEMINI_API_KEY")

# Verifica se a chave existe
if not chave:
    print("Erro: chave de API não encontrada.")

else:
    # Cria o cliente de comunicação com o Gemini
    cliente = genai.Client(api_key=chave)

    # Envia uma pergunta para o modelo
    resposta = cliente.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Explique em uma frase o que é inteligência artificial."
    )

    # Mostra a resposta no terminal
    print("\nResposta do Gemini:")
    print(resposta.text)
