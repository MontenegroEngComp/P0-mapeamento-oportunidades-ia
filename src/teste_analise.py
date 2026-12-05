import os
import json

from dotenv import load_dotenv
from google import genai

from analise import analisar_entrevista


historico_teste = [
    {
        "pergunta": "Qual atividade consome mais tempo?",
        "resposta": (
            "Toda semana preparo relatórios usando "
            "informações de vários documentos."
        )
    },
    {
        "pergunta": "Por que essa atividade é demorada?",
        "resposta": (
            "Os documentos chegam em formatos diferentes "
            "e preciso reorganizar o conteúdo manualmente."
        )
    },
    {
        "pergunta": "O que você gostaria de melhorar?",
        "resposta": "Gostaria de reduzir esse trabalho manual."
    }
]

if __name__ == "__main__":
    load_dotenv()

    chave = os.getenv("GEMINI_API_KEY")

    if not chave:
        raise ValueError("GEMINI_API_KEY não configurada.")

    cliente = genai.Client(api_key=chave)

    try:
        resultado = analisar_entrevista(cliente, historico_teste)

        print("=== ANÁLISE DA ENTREVISTA ===")
        print(json.dumps(
            resultado,
            indent=4,
            ensure_ascii=False
        ))

    except Exception:
        print("Não foi possível analisar a entrevista.")
