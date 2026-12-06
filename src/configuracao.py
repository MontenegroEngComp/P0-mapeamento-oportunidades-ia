import os

from dotenv import load_dotenv


MODELO_PADRAO = "gemini-3.5-flash-lite"
MAX_TOKENS_PADRAO = 8192
TIMEOUT_PADRAO = 60


class ErroConfiguracao(Exception):
    pass


def ler_texto(nome, padrao=""):
    valor = os.getenv(nome, "").strip()

    return valor or padrao


def ler_inteiro(nome, padrao):
    valor = ler_texto(nome)

    if not valor:
        return padrao

    try:
        numero = int(valor)

    except ValueError:
        raise ErroConfiguracao(
            f"{nome} deve ser um número inteiro maior que zero."
        ) from None

    if numero <= 0:
        raise ErroConfiguracao(
            f"{nome} deve ser um número inteiro maior que zero."
        )

    return numero


def ler_temperatura():
    valor = ler_texto("GEMINI_TEMPERATURA")

    if not valor:
        return None

    try:
        numero = float(valor.replace(",", "."))

    except ValueError:
        raise ErroConfiguracao(
            "GEMINI_TEMPERATURA deve ser um número entre 0 e 2."
        ) from None

    if not 0 <= numero <= 2:
        raise ErroConfiguracao(
            "GEMINI_TEMPERATURA deve ser um número entre 0 e 2."
        )

    return numero


def modelo_configurado():
    return ler_texto("GEMINI_MODELO", MODELO_PADRAO)


def opcoes_de_geracao(temperatura_padrao):
    temperatura = ler_temperatura()

    if temperatura is None:
        temperatura = temperatura_padrao

    return {
        "temperature": temperatura,
        "max_output_tokens": ler_inteiro(
            "GEMINI_MAX_TOKENS",
            MAX_TOKENS_PADRAO
        )
    }


def carregar_configuracao():
    load_dotenv()

    chave = ler_texto("GEMINI_API_KEY")

    if not chave:
        raise ErroConfiguracao(
            "A chave de acesso não foi configurada. "
            "Copie .env.example para .env e preencha GEMINI_API_KEY."
        )

    return {
        "chave": chave,
        "modelo": modelo_configurado(),
        "max_tokens": ler_inteiro(
            "GEMINI_MAX_TOKENS",
            MAX_TOKENS_PADRAO
        ),
        "temperatura": ler_temperatura(),
        "timeout_segundos": ler_inteiro(
            "GEMINI_TIMEOUT_SEGUNDOS",
            TIMEOUT_PADRAO
        )
    }
