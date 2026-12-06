import os
import unicodedata
from dotenv import load_dotenv
from google import genai
from google.genai import types

from analise import analisar_entrevista
from decisao import decidir_proxima_acao, nivel_resolvido
from relatorio import gerar_relatorio
from formatacao import formatar_relatorio
from recuperacao import executar_com_tentativas
from tratamento_erros import classificar_erro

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
    - Não combine duas perguntas usando "e", "ou"
      ou expressões semelhantes.
    - Prefira perguntas curtas.
    - Considere todo o histórico da entrevista.
    - Não repita perguntas já respondidas.
    - Aprofunde respostas vagas.
    - Investigue processos, não pessoas.
    - Não solicite informações sensíveis.
    - Não pergunte nomes de pessoas, clientes,
      empresas, sistemas internos ou ferramentas.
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
          "a primeira informação da lista acima."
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


PERGUNTAS_ROTEIRO = [
    "Em que parte dessa tarefa ocorrem atrasos, "
    "retrabalho ou erros?",
    "Que mudança mostraria que esse processo melhorou?",
    "Que processo compartilhado no seu departamento "
    "enfrenta uma dificuldade recorrente?",
    "Onde o trabalho passa entre áreas e se perde "
    "tempo ou informação?"
]


def pergunta_repetida(pergunta, historico):
    texto = pergunta.strip().lower()

    return any(
        interacao["pergunta"].strip().lower() == texto
        for interacao in historico
    )


def pergunta_do_roteiro(historico):
    for pergunta in PERGUNTAS_ROTEIRO:
        if not pergunta_repetida(pergunta, historico):
            return pergunta

    return None


def completar_lacunas(analise):
    niveis_pendentes = []

    if not nivel_resolvido(analise, "organizacional"):
        niveis_pendentes.append(
            "Dificuldades ou necessidades recorrentes do "
            "departamento ou da empresa ainda não foram "
            "investigadas."
        )

    if not nivel_resolvido(analise, "individual"):
        niveis_pendentes.append(
            "A rotina individual da pessoa entrevistada "
            "ainda não foi investigada."
        )

    if analise["informacoes_suficientes"] and niveis_pendentes:
        return niveis_pendentes

    return analise["lacunas"] + niveis_pendentes


def avisar_niveis_sem_achado(analise):
    nomes = {
        "individual": "rotina individual",
        "organizacional": "departamento ou empresa"
    }

    descricoes = {
        "ausencia_declarada": "a pessoa informou que não há dificuldades",
        "sem_informacao": "a pessoa não soube informar"
    }

    for nivel, nome in nomes.items():
        situacao = analise.get("situacao_" + nivel)

        if situacao in descricoes:
            print(f"Cobertura parcial em {nome}: {descricoes[situacao]}.")


def apresentar_relatorio(cliente, historico):
    print("\n=== GERANDO RELATÓRIO ===")

    try:
        relatorio = executar_com_tentativas(
            gerar_relatorio,
            cliente,
            historico
        )

        texto = formatar_relatorio(relatorio)

        print("\n" + texto)

        return True

    except Exception as erro:
        print(
            "\nNão foi possível gerar o relatório."
        )
        print(classificar_erro(erro))
        return False


def identificar_comando(texto):
    texto = texto.strip().lower()

    texto = unicodedata.normalize("NFD", texto)

    texto = "".join(
        caractere
        for caractere in texto
        if unicodedata.category(caractere) != "Mn"
    )

    if texto == "gerar relatorio":
        return "gerar_relatorio"

    return None


def iniciar_entrevista():
    load_dotenv()

    chave = os.getenv("GEMINI_API_KEY")

    if not chave:
        print("Erro: chave de API não configurada.")
        return

    cliente = genai.Client(api_key=chave)

    print("=== MAPEAMENTO INTELIGENTE DE IA ===")
    print("Não informe dados pessoais ou confidenciais.\n")

    print(
        "Digite 'gerar relatório' a qualquer momento "
        "para solicitar o encerramento da entrevista.\n"
    )

    pergunta = (
        "Qual atividade da sua rotina profissional "
        "consome mais tempo ou gera mais dificuldades?"
    )

    tipo = "principal"

    while True:

        if not pode_perguntar(entrevista, tipo):
            print("Limite de perguntas atingido.")
            entrevista["status"] = "incompleta"
            break

        resposta = receber_resposta(pergunta)

        comando = identificar_comando(resposta)

        if comando == "gerar_relatorio":

            print("\nVerificando as informações coletadas...")

            if not entrevista["historico"]:
                print(
                    "Ainda não existem respostas para analisar. "
                    "Responda à primeira pergunta."
                )
                continue

            try:
                analise = executar_com_tentativas(
                    analisar_entrevista,
                    cliente,
                    entrevista["historico"]
                )

                acao = decidir_proxima_acao(
                    entrevista,
                    analise
                )

            except Exception as erro:
                print(
                    "Não foi possível verificar as informações "
                    "neste momento."
                )
                print(classificar_erro(erro))
                continue

            if acao == "encerrar":
                print("\nAs informações são suficientes!")
                avisar_niveis_sem_achado(analise)
                entrevista["status"] = "concluida"
                break

            print(
                "\nAinda precisamos esclarecer algumas "
                "informações antes de gerar o relatório."
            )

            lacunas = analise.get("lacunas", [])

            if lacunas:
                print("Informação a esclarecer:")
                print("-", lacunas[0])

            elif not nivel_resolvido(analise, "individual"):
                print(
                    "Precisamos compreender melhor "
                    "uma atividade da sua rotina."
                )

            elif not nivel_resolvido(analise, "organizacional"):
                print(
                    "Precisamos investigar também "
                    "o departamento ou a empresa."
                )

            else:
                print(
                    "Precisamos compreender melhor "
                    "o processo, a dificuldade ou "
                    "a melhoria desejada."
                )

            print("\nVamos continuar a entrevista.\n")
            continue

        registrar_interacao(
            entrevista,
            tipo,
            pergunta,
            resposta
        )

        try:
            analise = executar_com_tentativas(
                analisar_entrevista,
                cliente,
                entrevista["historico"]
            )

            acao = decidir_proxima_acao(
                entrevista,
                analise
            )

        except Exception as erro:
            print("\nNão foi possível analisar a entrevista.")
            print(classificar_erro(erro))
            entrevista["status"] = "interrompida"
            break

        print("\nDecisão:", acao)

        if acao == "encerrar":
            print("\nInformações suficientes para o relatório!")
            avisar_niveis_sem_achado(analise)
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
            entrevista["status"] = "interrompida"
            break

        try:
            pergunta = executar_com_tentativas(
                gerar_pergunta,
                cliente,
                entrevista["historico"],
                completar_lacunas(analise)
            )

        except Exception as erro:
            print("\nNão foi possível continuar a entrevista.")
            print(classificar_erro(erro))
            entrevista["status"] = "interrompida"
            break

        if pergunta_repetida(pergunta, entrevista["historico"]):
            pergunta = pergunta_do_roteiro(entrevista["historico"])

            if pergunta is None:
                print("\nNão há novas perguntas pertinentes.")
                entrevista["status"] = "incompleta"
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

    if entrevista["status"] == "concluida":
        print("\nEntrevista concluída com sucesso.")

        apresentar_relatorio(
            cliente,
            entrevista["historico"]
        )

    elif entrevista["status"] == "incompleta":
        print(
            "\nA entrevista atingiu o limite de perguntas."
        )
        print(
            "O relatório poderá conter informações "
            "parciais e limitações."
        )

        apresentar_relatorio(
            cliente,
            entrevista["historico"]
        )

    else:
        print(
            "\nA entrevista foi interrompida."
        )
        print(
            "Nenhum relatório será gerado automaticamente."
        )


if __name__ == "__main__":
    iniciar_entrevista()
