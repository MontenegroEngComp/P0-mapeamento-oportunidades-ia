import os
import json

from dotenv import load_dotenv
from google import genai
from relatorio import gerar_relatorio

load_dotenv()

chave = os.getenv("GEMINI_API_KEY")

if not chave:
    raise ValueError("Chave de API não encontrada.")

cliente = genai.Client(api_key=chave)

historico = [
    {
        "pergunta": "Qual tarefa consome mais tempo?",
        "resposta": (
            "Preparo relatórios semanais com documentos "
            "em formatos diferentes. Preciso reorganizar "
            "os textos manualmente e gostaria de "
            "reduzir esse trabalho."
        )
    },
    {
        "pergunta": "Existe alguma dificuldade no departamento?",
        "resposta": (
            "A área recebe solicitações repetitivas "
            "em linguagem livre. A classificação e "
            "o encaminhamento são manuais. "
            "Queremos agilizar esse processo."
        )
    }
]

if __name__ == "__main__":
    try:
        resultado = gerar_relatorio(cliente, historico)

        print("\n=== RELATÓRIO DE OPORTUNIDADES ===")
        print(json.dumps(
            resultado,
            indent=4,
            ensure_ascii=False
        ))

    except Exception:
        print("Não foi possível gerar o relatório.")
