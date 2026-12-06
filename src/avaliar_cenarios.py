import builtins
import contextlib
import io
import json
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

import armazenamento
import checkpoint
import registro
import main
from formatacao import formatar_relatorio
from versao import VERSAO_APLICACAO, VERSAO_PROMPTS
from configuracao import modelo_configurado


PASTA_AVALIACAO = armazenamento.PASTA_PROJETO / "avaliacao"
ARQUIVO_CENARIOS = PASTA_AVALIACAO / "cenarios.json"
PASTA_RESULTADOS = PASTA_AVALIACAO / "resultados"
PAUSA_ENTRE_CENARIOS = 30
PAUSA_ENTRE_RESPOSTAS = 6


def isolar_dados():
    pasta = Path(tempfile.mkdtemp())

    checkpoint.ARQUIVO_CHECKPOINT = pasta / "entrevista.json"
    registro.ARQUIVO_REGISTRO = pasta / "execucao.log"
    armazenamento.PASTA_RELATORIOS = pasta / "relatorios"


def reiniciar_entrevista():
    main.entrevista.clear()
    main.entrevista.update({
        "perguntas_principais": 0,
        "perguntas_esclarecimento": 0,
        "historico": [],
        "informacoes": {
            "individual": [],
            "departamental": [],
            "transversal": []
        },
        "status": "em_andamento"
    })


def ler_registro():
    if not registro.ARQUIVO_REGISTRO.exists():
        return ""

    return registro.ARQUIVO_REGISTRO.read_text(encoding="utf-8")


def motivos_de_falha(texto):
    motivos = []

    for linha in texto.splitlines():
        if " falha " in linha:
            campos = linha.split(" falha ", 1)[1].split()
            motivos.append(
                " ".join(c for c in campos if not c.startswith("sessao="))
            )

    return motivos


def executar_cenario(cenario):
    registro_anterior = len(ler_registro())

    checkpoint.excluir_checkpoint()
    reiniciar_entrevista()

    respostas = list(cenario["respostas"])
    interromper_apos = cenario.get("interromper_apos")
    perguntas = []
    relatorios = []
    respondidas = 0
    interrompido = False

    gerar_original = main.gerar_relatorio

    def gerar_e_guardar(cliente, historico):
        relatorio = gerar_original(cliente, historico)
        relatorios.append(relatorio)
        return relatorio

    def entrada(texto=""):
        nonlocal respondidas, interrompido

        if "continuar de onde parou" in texto:
            return "s"

        if "(s/n)" in texto:
            return "n"

        if (
            interromper_apos is not None
            and respondidas == interromper_apos
            and not interrompido
        ):
            interrompido = True
            raise KeyboardInterrupt

        pergunta = texto.replace("\n> ", "").strip()

        if not perguntas or perguntas[-1] != pergunta:
            perguntas.append(pergunta)

        respondidas += 1
        time.sleep(PAUSA_ENTRE_RESPOSTAS)

        if respostas:
            return respostas.pop(0)

        return "pular"

    entrada_original = builtins.input
    builtins.input = entrada
    main.gerar_relatorio = gerar_e_guardar
    saida = io.StringIO()
    inicio = time.time()

    try:
        with contextlib.redirect_stdout(saida):
            try:
                main.iniciar_entrevista()

            except KeyboardInterrupt:
                reiniciar_entrevista()
                main.iniciar_entrevista()

    finally:
        builtins.input = entrada_original
        main.gerar_relatorio = gerar_original

    texto = saida.getvalue()
    motivos = motivos_de_falha(ler_registro()[registro_anterior:])

    return {
        "id": cenario["id"],
        "descricao": cenario["descricao"],
        "perguntas": perguntas,
        "principais": main.entrevista["perguntas_principais"],
        "esclarecimentos": main.entrevista["perguntas_esclarecimento"],
        "respostas_registradas": len(main.entrevista["historico"]),
        "status": main.entrevista["status"],
        "recusas_da_triagem": texto.count("A resposta não foi registrada."),
        "retomada": "Estado recuperado com sucesso!" in texto,
        "falha": (
            "Falha durante a análise." in texto
            or "Falha ao gerar a próxima pergunta." in texto
            or "Não foi possível gerar o relatório." in texto
            or bool(motivos)
        ),
        "motivos": motivos,
        "relatorio": relatorios[-1] if relatorios else None,
        "segundos": round(time.time() - inicio, 1)
    }


def montar_documento(resultados):
    linhas = ["# Avaliação com cenários sintéticos", ""]

    linhas.append(f"- Data: {datetime.now().isoformat(timespec='seconds')}")
    linhas.append(
        f"- Aplicação {VERSAO_APLICACAO}, instruções {VERSAO_PROMPTS}, "
        f"modelo {modelo_configurado()}"
    )
    linhas.append("")
    linhas.append(
        "| Cenário | Principais | Esclarecimentos | Status | "
        "Oportunidades | Recusas da triagem | Retomada | Falha | Segundos |"
    )
    linhas.append("|---|---|---|---|---|---|---|---|---|")

    def descrever_falha(r):
        if r["motivos"]:
            return "; ".join(r["motivos"])

        return "sim" if r["falha"] else "não"

    for r in resultados:
        oportunidades = (
            len(r["relatorio"]["oportunidades"])
            if r["relatorio"] else "sem relatório"
        )

        linhas.append(
            f"| {r['id']} | {r['principais']} | {r['esclarecimentos']} | "
            f"{r['status']} | {oportunidades} | {r['recusas_da_triagem']} | "
            f"{'sim' if r['retomada'] else 'não'} | "
            f"{descrever_falha(r)} | {r['segundos']} |"
        )

    linhas.append("")
    linhas.append("## Notas da revisão")
    linhas.append("")
    linhas.append(
        "Preencher com uma pessoa da área, de 1 (insuficiente) a 5 (ótimo)."
    )
    linhas.append("")
    linhas.append(
        "| Cenário | Cobertura | Fidelidade | Utilidade | "
        "Confidencialidade | Observações |"
    )
    linhas.append("|---|---|---|---|---|---|")

    for r in resultados:
        linhas.append(f"| {r['id']} |  |  |  |  |  |")

    for r in resultados:
        linhas.append("")
        linhas.append(f"## {r['id']}")
        linhas.append("")
        linhas.append(r["descricao"])
        linhas.append("")
        linhas.append("Perguntas feitas:")
        linhas.append("")

        for numero, pergunta in enumerate(r["perguntas"], start=1):
            linhas.append(f"{numero}. {pergunta}")

        linhas.append("")

        if r["relatorio"]:
            linhas.append("```text")
            linhas.append(formatar_relatorio(r["relatorio"]))
            linhas.append("```")
        else:
            linhas.append("Nenhum relatório foi gerado.")

    linhas.append("")

    return "\n".join(linhas)


def principal():
    cenarios = json.loads(ARQUIVO_CENARIOS.read_text(encoding="utf-8"))

    if len(sys.argv) > 1:
        escolhidos = set(sys.argv[1:])
        cenarios = [c for c in cenarios if c["id"] in escolhidos]

    isolar_dados()

    resultados = []

    for numero, cenario in enumerate(cenarios, start=1):
        print(f"Cenário {numero} de {len(cenarios)}: {cenario['id']}")

        resultado = executar_cenario(cenario)
        resultados.append(resultado)

        print(
            "  status:", resultado["status"],
            "| perguntas:", resultado["principais"],
            "+", resultado["esclarecimentos"],
            "| falha:",
            "; ".join(resultado["motivos"]) or (
                "sim" if resultado["falha"] else "não"
            )
        )

        if numero < len(cenarios):
            time.sleep(PAUSA_ENTRE_CENARIOS)

    PASTA_RESULTADOS.mkdir(parents=True, exist_ok=True)

    destino = PASTA_RESULTADOS / (
        "avaliacao-" + datetime.now().strftime("%Y%m%d-%H%M%S") + ".md"
    )
    destino.write_text(montar_documento(resultados), encoding="utf-8")

    print("Resultado gravado em:", destino)


if __name__ == "__main__":
    principal()
