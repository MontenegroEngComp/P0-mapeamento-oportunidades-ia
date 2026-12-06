import os

from dotenv import load_dotenv


MODELO_PADRAO = "gemini-3.5-flash-lite"


class ErroConfiguracao(Exception):
    pass


def ler_texto(nome, padrao=""):
    valor = os.getenv(nome, "").strip()

    return valor or padrao


def modelo_configurado():
    return ler_texto("GEMINI_MODELO", MODELO_PADRAO)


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
        "modelo": modelo_configurado()
    }
