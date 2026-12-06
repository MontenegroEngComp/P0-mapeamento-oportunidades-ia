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
