from google.genai import errors
from tratamento_erros import classificar_erro


def simular_erro_api(codigo):
    return errors.APIError(
        codigo,
        {
            "error": {
                "code": codigo,
                "message": "Erro simulado para teste"
            }
        }
    )


testes = [
    ("Autenticação", simular_erro_api(401)),
    ("Acesso negado", simular_erro_api(403)),
    ("Quota", simular_erro_api(429)),
    ("Servidor", simular_erro_api(503)),
    ("Conexão", ConnectionError()),
    ("Dados inválidos", ValueError()),
    ("Inesperado", RuntimeError())
]


for nome, erro in testes:
    print(f"\nTeste: {nome}")
    print(classificar_erro(erro))
