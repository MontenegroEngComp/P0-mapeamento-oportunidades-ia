import os
from dotenv import load_dotenv
from google import genai

from relatorio import gerar_relatorio
from formatacao import formatar_relatorio

load_dotenv()

chave = os.getenv("GEMINI_API_KEY")

if not chave:
    raise ValueError("Chave GEMINI_API_KEY não encontrada.")

cliente = genai.Client(api_key=chave)

historico = [
    {
        "pergunta": "Qual atividade consome mais tempo?",
        "resposta": (
            "Organizo relatórios semanais a partir de "
            "documentos em formatos diferentes. "
            "Isso gera retrabalho e gostaria de "
            "reduzir o tempo de preparação."
        )
    },
    {
        "pergunta": "Existe alguma dificuldade no departamento?",
        "resposta": (
            "Não conheço suficientemente os processos "
            "do departamento para indicar uma necessidade."
        )
    }
]

if __name__ == "__main__":
    try:
        relatorio = gerar_relatorio(cliente, historico)

        texto = formatar_relatorio(relatorio)

        print(texto)

    except Exception:
        print("Não foi possível produzir o relatório.")
