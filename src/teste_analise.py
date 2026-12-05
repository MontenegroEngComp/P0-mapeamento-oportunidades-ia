import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

chave = os.getenv("GEMINI_API_KEY")

if not chave:
    raise ValueError("GEMINI_API_KEY não configurada.")

cliente = genai.Client(api_key=chave)


def analisar_entrevista(historico):

    instrucoes = """
    Você analisa entrevistas de mapeamento de
    oportunidades de inteligência artificial.

    Identifique:
    1. Processo ou atividade descrita.
    2. Problema ou dificuldade identificada.
    3. Objetivo de melhoria.
    4. Informações que ainda estão faltando.
    5. Se a rotina individual foi investigada.
    6. Se o departamento ou empresa foi investigado.

    REGRAS:
    - Utilize somente informações do histórico.
    - Não invente informações.
    - Não confunda uma hipótese com um fato.
    - Se uma informação não estiver clara, use null.
    - Respostas genéricas ou vagas, como "meu trabalho
      é complicado" ou "quero que tudo seja mais fácil",
      não descrevem processo, problema ou objetivo.
      Nesses casos, use null no campo correspondente.
    - Avalie se processo, problema e objetivo
      estão suficientemente compreendidos.
    - Considere as informações suficientes quando
      processo, problema e objetivo estiverem presentes
      e coerentes entre si.
    - Um objetivo qualitativo é suficiente.
    - Métricas, volume, tempo gasto e ferramentas
      não são obrigatórios. Se faltarem, registre-os
      em lacunas sem bloquear a suficiência.
    - A suficiência não significa que todos os
      níveis da organização foram investigados.
    - Não solicite nem reproduza dados sensíveis.
    - Generalize referências identificáveis.
    - Retorne um objeto JSON com os campos:
      processo, problema, objetivo,
      informacoes_suficientes, lacunas,
      nivel_individual e nivel_organizacional.

    Tipos esperados:
    processo, problema, objetivo: texto ou null
    informacoes_suficientes: booleano
    lacunas: lista de textos
    nivel_individual: booleano
    nivel_organizacional: booleano
    """

    resposta = cliente.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=json.dumps(
            historico,
            ensure_ascii=False
        ),
        config=types.GenerateContentConfig(
            system_instruction=instrucoes,
            response_mime_type="application/json",
            temperature=0.2
        )
    )

    if not resposta.text:
        raise ValueError("O modelo retornou uma resposta vazia.")

    analise = json.loads(resposta.text)

    campos = {
        "processo",
        "problema",
        "objetivo",
        "informacoes_suficientes",
        "lacunas",
        "nivel_individual",
        "nivel_organizacional"
    }

    if not isinstance(analise, dict):
        raise ValueError("A resposta não é um objeto JSON.")

    if not campos.issubset(analise):
        raise ValueError("Faltam campos na análise.")

    for campo in ("processo", "problema", "objetivo"):
        valor = analise[campo]
        if valor is not None and not isinstance(valor, str):
            raise ValueError(f"Campo inválido: {campo}")

    for campo in (
        "informacoes_suficientes",
        "nivel_individual",
        "nivel_organizacional"
    ):
        if not isinstance(analise[campo], bool):
            raise ValueError(f"Campo inválido: {campo}")

    if not isinstance(analise["lacunas"], list):
        raise ValueError("O campo lacunas deve ser uma lista.")

    if not all(
        isinstance(item, str) for item in analise["lacunas"]
    ):
        raise ValueError("As lacunas devem ser textos.")

    return analise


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
    try:
        resultado = analisar_entrevista(historico_teste)

        print("=== ANÁLISE DA ENTREVISTA ===")
        print(json.dumps(
            resultado,
            indent=4,
            ensure_ascii=False
        ))

    except Exception:
        print("Não foi possível analisar a entrevista.")
