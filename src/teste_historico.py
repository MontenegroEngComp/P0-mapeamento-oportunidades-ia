import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

chave = os.getenv("GEMINI_API_KEY")

if not chave:
    raise ValueError("GEMINI_API_KEY não configurada.")

cliente = genai.Client(api_key=chave)

instrucoes = """
Você é um entrevistador que identifica oportunidades
de aplicação de inteligência artificial no trabalho.

Analise o histórico fornecido e formule a próxima
pergunta da entrevista.

Regras:
- Faça apenas UMA pergunta.
- Considere todas as respostas anteriores.
- Não repita perguntas já respondidas.
- Aprofunde dificuldades que ainda não estão claras.
- Investigue processos, não pessoas.
- Não solicite nomes, credenciais ou dados sensíveis.
- Não invente informações.
- Responda somente com a próxima pergunta.

O objetivo é compreender processos, dificuldades
e melhorias desejadas.

REGRAS PARA FORMULAR PERGUNTAS:

- Faça exatamente UMA pergunta por resposta.
- Cada pergunta deve investigar apenas UM aspecto.
- Não combine duas perguntas usando "e", "ou" ou expressões semelhantes.
- Prefira perguntas curtas e objetivas.
- Não investigue informações que já foram esclarecidas.
- Priorize a lacuna mais importante para compreender a necessidade.
- Não solicite dados sensíveis ou identificáveis.
"""

historico = [
    {
        "tipo": "principal",
        "pergunta": "Qual atividade consome mais tempo?",
        "resposta": "Organizar relatórios."
    },
    {
        "tipo": "esclarecimento",
        "pergunta": "Por que essa atividade é demorada?",
        "resposta": "Recebo documentos em formatos diferentes."
    }
]

def preparar_historico(historico):
    texto = ""

    for interacao in historico:
        texto += "Pergunta: " + interacao["pergunta"] + "\n"
        texto += "Resposta: " + interacao["resposta"] + "\n\n"

    return texto


texto_historico = preparar_historico(historico)

solicitacao = (
    "Histórico da entrevista:\n\n"
    + texto_historico
    + "Formule a próxima pergunta com base no histórico."
)

resposta = cliente.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=solicitacao,
    config=types.GenerateContentConfig(
        system_instruction=instrucoes,
        temperature=0.3
    )
)

print("=== HISTÓRICO ENVIADO AO GEMINI ===")
print(texto_historico)

print("=== PRÓXIMA PERGUNTA ===")
print(resposta.text)
