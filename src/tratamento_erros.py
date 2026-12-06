from google.genai import errors

ERROS_DE_REDE = {"TimeoutException", "TransportError"}


def erro_de_rede(erro):
    if isinstance(erro, (TimeoutError, ConnectionError, OSError)):
        return True

    return any(
        classe.__name__ in ERROS_DE_REDE
        for classe in type(erro).__mro__
    )


def classificar_erro(erro):

    if isinstance(erro, errors.APIError):

        codigo = erro.code

        if codigo == 400 and "api key" in str(erro).lower():
            return "Falha de autenticação. Verifique a API key."

        if codigo == 400:
            return "A solicitação enviada à IA é inválida."

        if codigo == 401:
            return "Falha de autenticação. Verifique a API key."

        if codigo == 403:
            return "Acesso negado. Verifique as permissões da API."

        if codigo == 404:
            return (
                "O modelo solicitado não foi encontrado. "
                "Verifique GEMINI_MODELO."
            )

        if codigo == 429:
            return (
                "Limite de uso da API atingido. "
                "Tente novamente quando a quota estiver disponível."
            )

        if 500 <= codigo < 600:
            return (
                "O serviço de IA está indisponível. "
                "Tente novamente mais tarde."
            )

        return "O serviço de IA retornou um erro."

    if erro_de_rede(erro):
        return "Falha ou demora na conexão com o serviço."

    if isinstance(erro, (ValueError, KeyError, TypeError)):
        return (
            "O serviço de IA devolveu uma resposta vazia "
            "ou em formato inesperado."
        )

    return "Ocorreu um erro inesperado na aplicação."
