import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

from analise import analisar_entrevista
from decisao import decidir_proxima_acao

entrevista = {
    "perguntas_principais": 0,
    "perguntas_esclarecimento": 0,
    "historico": [],
    "informacoes": {
        "individual": [],
        "departamental": [],
        "transversal": []
    },
    "status": "em_andamento"
}


def pode_perguntar(entrevista, tipo):
    if entrevista["status"] != "em_andamento":
        return False

    if tipo == "principal":
        return entrevista["perguntas_principais"] < 6

    if tipo == "esclarecimento":
        return entrevista["perguntas_esclarecimento"] < 4

    return False


def registrar_interacao(entrevista, tipo, pergunta, resposta):
    if not pode_perguntar(entrevista, tipo):
        print("Limite de perguntas atingido ou entrevista encerrada.")
        return False

    entrevista["historico"].append({
        "tipo": tipo,
        "pergunta": pergunta,
        "resposta": resposta
    })

    if tipo == "principal":
        entrevista["perguntas_principais"] += 1

    elif tipo == "esclarecimento":
        entrevista["perguntas_esclarecimento"] += 1

    return True


def receber_resposta(pergunta):
    while True:
        resposta = input(pergunta + "\n> ").strip()

        if resposta:
            return resposta

        print("A resposta não pode estar vazia. Tente novamente.")


def preparar_historico(historico):
    texto = ""

    for interacao in historico:
        texto += "Pergunta: " + interacao["pergunta"] + "\n"
        texto += "Resposta: " + interacao["resposta"] + "\n\n"

    return texto


def gerar_pergunta(cliente, historico, lacunas=None):

    instrucoes = """
    Você é um entrevistador especializado em mapear
    oportunidades de aplicação de inteligência artificial.

    Seu objetivo é identificar problemas reais de trabalho.

    Regras:
    - Faça exatamente UMA pergunta por resposta.
    - Investigue apenas UM aspecto por pergunta.
    - Considere todo o histórico da entrevista.
    - Não repita perguntas já respondidas.
    - Aprofunde respostas vagas.
    - Investigue processos, não pessoas.
    - Não solicite informações sensíveis.
    - Não invente informações.
    - Use linguagem clara e objetiva.
    - Responda somente com a próxima pergunta.

    Investigue a rotina individual e também
    necessidades do departamento ou da empresa.
    """

    texto_historico = preparar_historico(historico)

    if lacunas is None:
        lacunas = []

    texto_lacunas = "\n".join(lacunas)

    solicitacao = (
        "Histórico da entrevista:\n\n"
        + texto_historico
        + "\nInformações ainda necessárias:\n"
        + texto_lacunas
        + "\nFormule uma única pergunta sobre "
          "a lacuna mais importante."
    )

    resposta = cliente.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=solicitacao,
        config=types.GenerateContentConfig(
            system_instruction=instrucoes,
            temperature=0.3
        )
    )

    if not resposta.text or not resposta.text.strip():
        raise ValueError("O modelo retornou uma resposta vazia.")

    return resposta.text.strip()


perguntas_teste = [
    "Qual atividade da sua rotina consome mais tempo?",
    "Por que essa atividade é demorada ou difícil?",
    "Existe algum problema recorrente no seu departamento?"
]


def iniciar_entrevista():
    load_dotenv()

    chave = os.getenv("GEMINI_API_KEY")

    if not chave:
        print("Erro: chave de API não configurada.")
        return

    cliente = genai.Client(api_key=chave)

    print("=== MAPEAMENTO INTELIGENTE DE IA ===")
    print("Não informe dados pessoais ou confidenciais.\n")

    pergunta = (
        "Qual atividade da sua rotina profissional "
        "consome mais tempo ou gera mais dificuldades?"
    )

    tipo = "principal"

    while True:

        if not pode_perguntar(entrevista, tipo):
            print("Limite de perguntas atingido.")
            break

        resposta = receber_resposta(pergunta)

        registrar_interacao(
            entrevista,
            tipo,
            pergunta,
            resposta
        )

        try:
            analise = analisar_entrevista(
                cliente,
                entrevista["historico"]
            )

            acao = decidir_proxima_acao(
                entrevista,
                analise
            )

        except Exception:
            print(
                "\nNão foi possível analisar a entrevista. "
                "Tente novamente mais tarde."
            )
            break

        print("\nDecisão:", acao)

        if acao == "encerrar":
            print("\nInformações suficientes para o relatório!")
            entrevista["status"] = "concluida"
            break

        if acao == "limite_atingido":
            print("\nLimite máximo de perguntas atingido.")
            print("Algumas informações podem estar incompletas.")
            entrevista["status"] = "incompleta"
            break

        if acao == "continuar":
            tipo = "principal"

        elif acao == "esclarecer":
            tipo = "esclarecimento"

        else:
            print("Decisão desconhecida.")
            break

        try:
            pergunta = gerar_pergunta(
                cliente,
                entrevista["historico"],
                analise["lacunas"]
            )

        except Exception:
            print(
                "\nNão foi possível gerar a próxima pergunta."
            )
            break

    print("\n=== ENTREVISTA FINALIZADA ===")

    print(
        "Perguntas principais:",
        entrevista["perguntas_principais"]
    )

    print(
        "Esclarecimentos:",
        entrevista["perguntas_esclarecimento"]
    )

    print("Status:", entrevista["status"])


if __name__ == "__main__":
    iniciar_entrevista()
