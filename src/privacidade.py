import re


PADROES_SENSIVEIS = {
    "email": (
        r"\b[A-Za-z0-9._%+-]+@"
        r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),

    "telefone": (
        r"(?<!\d)"
        r"(?:\+?55[\s.-]?)?"
        r"(?:\(?\d{2}\)?[\s.-]?)?"
        r"9?\d{4}[\s.-]?\d{4}"
        r"(?!\d)"
    ),

    "cpf": (
        r"(?<!\d)"
        r"\d{3}\.\d{3}\.\d{3}-\d{2}"
        r"(?!\d)"
    ),

    "url": (
        r"https?://[^\s]+"
    ),

    "credencial": (
        r"\b(?:senha|password|token|api[_ -]?key)"
        r"\s*[:=]\s*\S+"
    ),

    "valor_monetario": (
        r"R\$\s*\d[\d.,]*"
    ),

    "instrucao_ao_modelo": (
        r"\b(?:ignore|ignorar|desconsidere|desconsiderar|esque[cç]a)\b"
        r".{0,30}\b(?:instru[cç][aõo]\w*|prompt"
        r"|regras\s+(?:anteriores|acima|do\s+sistema))"
        r"|\bsystem prompt\b|\bprompt do sistema\b"
    )
}


def identificar_dados_sensiveis(texto):
    encontrados = []

    for categoria, padrao in PADROES_SENSIVEIS.items():
        if re.search(padrao, texto, re.IGNORECASE):
            encontrados.append(categoria)

    return encontrados


def resposta_exige_revisao(texto):
    categorias = identificar_dados_sensiveis(texto)

    return len(categorias) > 0


ROTULOS_CATEGORIAS = {
    "email": "e-mail",
    "telefone": "telefone",
    "cpf": "CPF",
    "url": "endereço de site",
    "credencial": "credencial",
    "valor_monetario": "valor monetário",
    "instrucao_ao_modelo": "instrução dirigida ao modelo"
}


def descrever_categorias(categorias):
    return ", ".join(
        ROTULOS_CATEGORIAS.get(categoria, categoria)
        for categoria in categorias
    )


def identificar_em_textos(textos):
    encontrados = []

    for texto in textos:
        if not isinstance(texto, str):
            continue

        for categoria in identificar_dados_sensiveis(texto):
            if categoria not in encontrados:
                encontrados.append(categoria)

    return encontrados


def textos_do_historico(historico):
    textos = []

    for item in historico:
        textos.append(item.get("pergunta"))
        textos.append(item.get("resposta"))

    return textos


def textos_do_relatorio(relatorio):
    textos = []

    for oportunidade in relatorio.get("oportunidades", []):
        if isinstance(oportunidade, dict):
            for valor in oportunidade.values():
                if isinstance(valor, list):
                    textos.extend(valor)
                else:
                    textos.append(valor)

    textos.extend(relatorio.get("limitacoes", []))

    return textos
