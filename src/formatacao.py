CHECKLIST = [
    "Não há nomes de pessoas",
    "Não há nomes de sistemas, clientes ou fornecedores",
    "Não há valores, credenciais ou dados sigilosos",
    "Nenhuma descrição identifica uma pessoa pelo contexto",
    "Posso enviar com segurança"
]

SECOES_TEXTO = [
    ("Processo atual", "processo_atual"),
    ("Contexto da necessidade", "contexto"),
    ("Justificativa da IA", "justificativa_ia"),
    ("Fundamentação", "fundamentacao")
]

SECOES_LISTA = [
    ("Lacunas de informação", "lacunas"),
    ("Dependências", "dependencias"),
    ("Riscos", "riscos"),
    ("Hipóteses a confirmar", "hipoteses")
]


def formatar_relatorio(relatorio):
    linhas = []

    linhas.append("=== MAPEAMENTO DE OPORTUNIDADES DE IA ===")
    linhas.append("")

    oportunidades = relatorio["oportunidades"]

    if not oportunidades:
        linhas.append(
            "Nenhuma oportunidade suficientemente "
            "fundamentada foi identificada."
        )
        linhas.append("")

    for numero, oportunidade in enumerate(
        oportunidades, start=1
    ):
        linhas.append(f"--- OPORTUNIDADE {numero} ---")
        linhas.append("")
        linhas.append(f"Escopo: {oportunidade['escopo']}")
        linhas.append(f"Área ou função: {oportunidade['area']}")
        linhas.append(f"Tipo de tarefa: {oportunidade['tipo_tarefa']}")
        linhas.append(f"Tipo de IA: {oportunidade['tipo_ia']}")

        for titulo, campo in SECOES_TEXTO:
            linhas.append(f"{titulo}:")
            linhas.append(oportunidade[campo])

        linhas.append(
            f"Benefício esperado: {oportunidade['beneficio']}"
        )
        linhas.append(
            f"Primeiro passo: {oportunidade['primeiro_passo']}"
        )

        for titulo, campo in SECOES_LISTA:
            itens = oportunidade[campo]

            if itens:
                linhas.append(f"{titulo}:")

                for item in itens:
                    linhas.append(f"- {item}")

        linhas.append("")

    linhas.append("=== LIMITAÇÕES ===")

    if relatorio["limitacoes"]:
        for limitacao in relatorio["limitacoes"]:
            linhas.append(f"- {limitacao}")
    else:
        linhas.append(
            "Nenhuma limitação adicional foi registrada."
        )

    linhas.append("")
    linhas.append("=== CHECKLIST DE CONFIDENCIALIDADE ===")

    for item in CHECKLIST:
        linhas.append(f"[ ] {item}")

    linhas.append("")
    linhas.append(
        "ATENÇÃO: o checklist deve ser confirmado "
        "pelo usuário antes de compartilhar o relatório."
    )

    return "\n".join(linhas)


def formatar_markdown(relatorio, metadados):
    linhas = ["# Mapeamento de oportunidades de IA", ""]

    linhas.append(f"- Gerado em: {metadados['gerado_em']}")
    linhas.append(f"- Sessão: {metadados['sessao']}")
    linhas.append(
        f"- Aplicação {metadados['aplicacao']}, "
        f"instruções {metadados['prompts']}, "
        f"modelo {metadados['modelo']}"
    )
    linhas.append(
        f"- Entrevista: {metadados['entrevista']['status']}, "
        f"{metadados['entrevista']['perguntas_principais']} perguntas "
        f"principais e "
        f"{metadados['entrevista']['perguntas_esclarecimento']} "
        f"esclarecimentos"
    )
    linhas.append("- Situação: aprovado para exportação por quem o gerou")
    linhas.append("")

    oportunidades = relatorio["oportunidades"]

    if not oportunidades:
        linhas.append(
            "Nenhuma oportunidade suficientemente "
            "fundamentada foi identificada."
        )
        linhas.append("")

    for numero, oportunidade in enumerate(oportunidades, start=1):
        linhas.append(
            f"## Oportunidade {numero}: {oportunidade['tipo_tarefa']}"
        )
        linhas.append("")
        linhas.append(f"- Escopo: {oportunidade['escopo']}")
        linhas.append(f"- Área ou função: {oportunidade['area']}")
        linhas.append(f"- Tipo de IA: {oportunidade['tipo_ia']}")
        linhas.append("")

        for titulo, campo in SECOES_TEXTO:
            linhas.append(f"**{titulo}.** {oportunidade[campo]}")
            linhas.append("")

        linhas.append(
            f"**Benefício esperado.** {oportunidade['beneficio']}"
        )
        linhas.append("")
        linhas.append(
            f"**Primeiro passo.** {oportunidade['primeiro_passo']}"
        )
        linhas.append("")

        for titulo, campo in SECOES_LISTA:
            itens = oportunidade[campo]

            if itens:
                linhas.append(f"**{titulo}**")
                linhas.append("")

                for item in itens:
                    linhas.append(f"- {item}")

                linhas.append("")

    linhas.append("## Limitações")
    linhas.append("")

    if relatorio["limitacoes"]:
        for limitacao in relatorio["limitacoes"]:
            linhas.append(f"- {limitacao}")
    else:
        linhas.append("Nenhuma limitação adicional foi registrada.")

    linhas.append("")
    linhas.append("## Checklist de confidencialidade")
    linhas.append("")

    for item in CHECKLIST:
        linhas.append(f"- [ ] {item}")

    linhas.append("")

    return "\n".join(linhas)
