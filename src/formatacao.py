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

        linhas.append(
            f"Escopo: {oportunidade['escopo']}"
        )

        linhas.append(
            f"Área ou função: {oportunidade['area']}"
        )

        linhas.append(
            "Contexto da necessidade:"
        )
        linhas.append(oportunidade["contexto"])

        linhas.append(
            f"Tipo de tarefa: {oportunidade['tipo_tarefa']}"
        )

        linhas.append(
            f"Tipo de IA: {oportunidade['tipo_ia']}"
        )

        linhas.append(
            "Justificativa da IA:"
        )
        linhas.append(oportunidade["justificativa_ia"])

        linhas.append(
            f"Benefício esperado: {oportunidade['beneficio']}"
        )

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

    checklist = [
        "Não há nomes de pessoas",
        "Não há nomes de sistemas, clientes ou fornecedores",
        "Não há valores, credenciais ou dados sigilosos",
        "Nenhuma descrição identifica uma pessoa pelo contexto",
        "Posso enviar com segurança"
    ]

    for item in checklist:
        linhas.append(f"[ ] {item}")

    linhas.append("")
    linhas.append(
        "ATENÇÃO: o checklist deve ser confirmado "
        "pelo usuário antes de compartilhar o relatório."
    )

    return "\n".join(linhas)
