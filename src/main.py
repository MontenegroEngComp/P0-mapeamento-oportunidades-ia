import unicodedata
from google import genai
from google.genai import types

from configuracao import (
    ErroConfiguracao,
    carregar_configuracao,
    modelo_configurado,
    opcoes_de_geracao
)
from analise import analisar_entrevista
from decisao import decidir_proxima_acao, nivel_resolvido
from relatorio import gerar_relatorio
from formatacao import formatar_relatorio
from recuperacao import executar_com_tentativas
from tratamento_erros import classificar_erro
from checkpoint import (
    salvar_checkpoint,
    carregar_checkpoint,
    excluir_checkpoint
)
from registro import registrar_evento, registrar_falha
from privacidade import (
    identificar_dados_sensiveis,
    identificar_em_textos,
    descrever_categorias,
    textos_do_historico,
    textos_do_relatorio
)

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

        if not resposta:
            print("A resposta não pode estar vazia. Tente novamente.")
            continue

        categorias = identificar_dados_sensiveis(resposta)

        if not categorias:
            return resposta

        registrar_evento(
            "resposta_recusada",
            categorias=",".join(categorias)
        )

        print()
        print("A resposta não foi registrada.")
        print(
            "Possíveis dados sensíveis:",
            descrever_categorias(categorias)
        )
        print("Reformule em termos genéricos, sem esses detalhes.")
        print()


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
        model=modelo_configurado(),
        contents=solicitacao,
        config=types.GenerateContentConfig(
            system_instruction=instrucoes,
            **opcoes_de_geracao(0.3)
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
        for tentativa in range(2):
            relatorio = executar_com_tentativas(
                gerar_relatorio,
                cliente,
                historico
            )

            categorias = identificar_em_textos(
                textos_do_relatorio(relatorio)
            )

            if not categorias:
                break

            registrar_evento(
                "relatorio_retido",
                categorias=",".join(categorias)
            )

            print()
            print("O rascunho do relatório foi retido.")
            print(
                "Possíveis dados sensíveis:",
                descrever_categorias(categorias)
            )

            if tentativa == 0:
                print("Gerando uma nova versão...")

        if categorias:
            print()
            print("O relatório não será exibido.")
            return False

        texto = formatar_relatorio(relatorio)

        print("\n" + texto)

        registrar_evento(
            "relatorio_apresentado",
            oportunidades=len(relatorio["oportunidades"])
        )

        return True

    except Exception as erro:
        registrar_falha("relatorio", erro)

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


def processar_ultima_resposta(cliente):
    analise = executar_com_tentativas(
        analisar_entrevista,
        cliente,
        entrevista["historico"]
    )

    acao = decidir_proxima_acao(
        entrevista,
        analise
    )

    return acao, analise


def preparar_relatorio(status):
    entrevista["status"] = status

    salvar_checkpoint(
        entrevista,
        fase="gerando_relatorio"
    )


def criar_cliente(configuracao):
    return genai.Client(
        api_key=configuracao["chave"],
        http_options=types.HttpOptions(
            timeout=configuracao["timeout_segundos"] * 1000
        )
    )


def iniciar_entrevista():
    try:
        configuracao = carregar_configuracao()

    except ErroConfiguracao as erro:
        registrar_evento("configuracao_invalida")

        print("Erro de configuração.")
        print(erro)
        return

    cliente = criar_cliente(configuracao)

    registrar_evento(
        "inicio",
        modelo=configuracao["modelo"],
        max_tokens=configuracao["max_tokens"],
        temperatura=configuracao["temperatura"],
        timeout_segundos=configuracao["timeout_segundos"]
    )

    print("\n=== MAPEAMENTO INTELIGENTE DE IA ===")
    print("Não informe dados pessoais ou confidenciais.")
    print("Descreva as situações de trabalho em termos genéricos.")
    print(
        "A triagem automática não reconhece nomes de pessoas, "
        "clientes ou sistemas: confira antes de enviar."
    )
    print("Digite 'gerar relatório' para solicitar o relatório.\n")

    pergunta = (
        "Qual atividade da sua rotina profissional "
        "consome mais tempo ou gera mais dificuldades?"
    )

    tipo = "principal"
    fase = "aguardando_resposta"

    try:
        dados = carregar_checkpoint()

    except (ValueError, OSError, UnicodeError) as erro:
        registrar_falha("checkpoint", erro)

        print("Não foi possível recuperar o checkpoint.")
        print("O arquivo salvo está corrompido ou incompleto.")
        print("O arquivo existente não será sobrescrito.")
        print(
            "Para iniciar uma nova entrevista, apague o arquivo "
            "checkpoints/entrevista.json e execute o programa novamente."
        )
        return

    if dados is not None:
        print("Foi encontrada uma entrevista anterior.")

        opcao = input(
            "Deseja continuar de onde parou? (s/n): "
        ).strip().lower()

        categorias = []

        if opcao == "s":
            categorias = identificar_em_textos(
                textos_do_historico(dados["entrevista"]["historico"])
                + [dados["pergunta_pendente"]]
            )

        if categorias:
            print()
            print(
                "A entrevista salva contém possíveis dados sensíveis:",
                descrever_categorias(categorias)
            )
            print("Ela não será exibida nem enviada ao modelo.")

            descartar = input(
                "Deseja excluí-la e iniciar uma nova entrevista? (s/n): "
            ).strip().lower()

            registrar_evento(
                "checkpoint_com_dados_sensiveis",
                categorias=",".join(categorias),
                descartado=descartar == "s"
            )

            if descartar != "s":
                print("O checkpoint foi preservado.")
                return

            excluir_checkpoint()
            print()
            print("Iniciando uma nova entrevista.")

        elif opcao == "s":
            entrevista.clear()
            entrevista.update(dados["entrevista"])

            fase = dados["fase"]
            pergunta = dados["pergunta_pendente"]
            tipo = dados["tipo_pendente"]

            registrar_evento(
                "entrevista_retomada",
                fase=fase,
                principais=entrevista["perguntas_principais"],
                esclarecimentos=entrevista["perguntas_esclarecimento"]
            )

            print("\nEstado recuperado com sucesso!")

        else:
            excluir_checkpoint()
            print("\nIniciando uma nova entrevista.")

    while True:

        if fase == "aguardando_resposta":

            if not pode_perguntar(entrevista, tipo):
                print("Limite de perguntas atingido.")

                preparar_relatorio("incompleta")
                fase = "gerando_relatorio"
                continue

            salvar_checkpoint(
                entrevista,
                pergunta,
                tipo,
                fase="aguardando_resposta"
            )

            resposta = receber_resposta(pergunta)

            comando = identificar_comando(resposta)

            if comando == "gerar_relatorio":

                if not entrevista["historico"]:
                    print(
                        "\nAinda não existem informações "
                        "para elaborar um relatório."
                    )
                    continue

                print("\nVerificando informações coletadas...")

                try:
                    acao, analise = processar_ultima_resposta(
                        cliente
                    )

                except Exception as erro:
                    registrar_falha("analise", erro)
                    print(classificar_erro(erro))
                    continue

                if acao == "encerrar":
                    avisar_niveis_sem_achado(analise)
                    preparar_relatorio("concluida")
                    fase = "gerando_relatorio"
                    continue

                if acao == "limite_atingido":
                    preparar_relatorio("incompleta")
                    fase = "gerando_relatorio"
                    continue

                print(
                    "\nAinda precisamos de mais informações."
                )

                lacunas = completar_lacunas(analise)

                if lacunas:
                    print("Principal lacuna:", lacunas[0])
                else:
                    print(
                        "Precisamos esclarecer melhor "
                        "algum aspecto da necessidade."
                    )

                print("Vamos continuar a entrevista.\n")
                continue

            registrado = registrar_interacao(
                entrevista,
                tipo,
                pergunta,
                resposta
            )

            if not registrado:
                print("Não foi possível registrar a resposta.")
                break

            fase = "processando_resposta"

            salvar_checkpoint(
                entrevista,
                fase="processando_resposta"
            )

            registrar_evento(
                "resposta_registrada",
                tipo=tipo,
                principais=entrevista["perguntas_principais"],
                esclarecimentos=entrevista["perguntas_esclarecimento"]
            )

        if fase == "processando_resposta":

            print("\nAnalisando as informações...")

            try:
                acao, analise = processar_ultima_resposta(
                    cliente
                )

            except Exception as erro:
                registrar_falha("analise", erro)

                print("\nFalha durante a análise.")
                print(classificar_erro(erro))
                print("Sua resposta permanece no checkpoint.")
                break

            registrar_evento("analise_concluida", decisao=acao)

            print("Decisão:", acao)

            if acao == "encerrar":
                avisar_niveis_sem_achado(analise)
                preparar_relatorio("concluida")
                fase = "gerando_relatorio"
                continue

            if acao == "limite_atingido":
                preparar_relatorio("incompleta")
                fase = "gerando_relatorio"
                continue

            if acao == "continuar":
                tipo = "principal"

            elif acao == "esclarecer":
                tipo = "esclarecimento"

            else:
                print("Decisão desconhecida.")
                break

            try:
                pergunta = executar_com_tentativas(
                    gerar_pergunta,
                    cliente,
                    entrevista["historico"],
                    completar_lacunas(analise)
                )

            except Exception as erro:
                registrar_falha("pergunta", erro)

                print("\nFalha ao gerar a próxima pergunta.")
                print(classificar_erro(erro))
                print("O histórico permanece salvo.")
                break

            if pergunta_repetida(pergunta, entrevista["historico"]):
                pergunta = pergunta_do_roteiro(entrevista["historico"])

                if pergunta is None:
                    print("\nNão há novas perguntas pertinentes.")

                    preparar_relatorio("incompleta")
                    fase = "gerando_relatorio"
                    continue

            fase = "aguardando_resposta"

            salvar_checkpoint(
                entrevista,
                pergunta,
                tipo,
                fase="aguardando_resposta"
            )

            registrar_evento("pergunta_gerada", tipo=tipo)

            continue

        if fase == "gerando_relatorio":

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

            registrar_evento(
                "entrevista_finalizada",
                status=entrevista["status"],
                principais=entrevista["perguntas_principais"],
                esclarecimentos=entrevista["perguntas_esclarecimento"]
            )

            sucesso = apresentar_relatorio(
                cliente,
                entrevista["historico"]
            )

            if sucesso:
                excluir_checkpoint()
                print("\nRelatório apresentado com sucesso.")
            else:
                print(
                    "\nA geração não foi concluída. "
                    "O checkpoint foi preservado."
                )

            break

        print("Fase desconhecida.")
        break


if __name__ == "__main__":
    try:
        iniciar_entrevista()

    except (KeyboardInterrupt, EOFError):
        registrar_evento("execucao_interrompida")

        print(
            "\nExecução interrompida. "
            "O último checkpoint salvo foi preservado."
        )
