from google.genai import errors


def classificar_erro(erro):

    if isinstance(erro, errors.APIError):

        codigo = erro.code

        if codigo == 400:
            return "A solicitação enviada à IA é inválida."

        if codigo == 401:
            return "Falha de autenticação. Verifique a API key."

        if codigo == 403:
            return "Acesso negado. Verifique as permissões da API."

        if codigo == 404:
            return "O modelo solicitado não foi encontrado."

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

    if isinstance(erro, (TimeoutError, ConnectionError, OSError)):
        return "Falha ou demora na conexão com o serviço."

    if isinstance(erro, (ValueError, KeyError, TypeError)):
        return "A resposta recebida contém dados inválidos."

    return "Ocorreu um erro inesperado na aplicação."
