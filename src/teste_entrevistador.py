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
Você é um entrevistador especializado em identificar
oportunidades de aplicação de inteligência artificial
em atividades profissionais.

Seu objetivo é compreender problemas reais de trabalho.

Regras:
1. Faça apenas UMA pergunta por resposta.
2. Use linguagem clara, objetiva e profissional.
3. Explore dificuldades relacionadas a processos,
   tarefas repetitivas, retrabalho e erros.
4. Não solicite informações sensíveis.
5. Não solicite nomes de pessoas, clientes, sistemas
   internos, credenciais ou valores confidenciais.
6. Se a resposta for vaga, faça uma pergunta que
   ajude a compreender melhor a dificuldade.
7. Não invente informações.
8. Responda somente com a próxima pergunta.

Neste teste, você está investigando a rotina individual.
"""

resposta_usuario = (
    "Passo muito tempo organizando relatórios."
)

resposta = cliente.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=resposta_usuario,
    config=types.GenerateContentConfig(
        system_instruction=instrucoes,
        temperature=0.3
    )
)

print("=== TESTE DO ENTREVISTADOR ===")
print("\nResposta informada:")
print(resposta_usuario)

print("\nPergunta gerada pela IA:")
print(resposta.text)
