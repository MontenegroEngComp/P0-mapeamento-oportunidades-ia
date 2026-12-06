import os

import configuracao
from configuracao import (
    ErroConfiguracao,
    carregar_configuracao,
    opcoes_de_geracao
)


configuracao.load_dotenv = lambda: None

VARIAVEIS = (
    "GEMINI_API_KEY",
    "GEMINI_MODELO",
    "GEMINI_MAX_TOKENS",
    "GEMINI_TEMPERATURA",
    "GEMINI_TIMEOUT_SEGUNDOS"
)


def definir_ambiente(valores):
    for nome in VARIAVEIS:
        os.environ.pop(nome, None)

    os.environ.update(valores)


def mensagem_de_erro(valores):
    definir_ambiente(valores)

    try:
        carregar_configuracao()

    except ErroConfiguracao as erro:
        return str(erro)

    return None


definir_ambiente({"GEMINI_API_KEY": "chave-ficticia"})

padrao = carregar_configuracao()

print("Valores padrão")
print("Modelo:", padrao["modelo"])
print("Limite de tokens:", padrao["max_tokens"])
print("Temperatura:", padrao["temperatura"])
print("Tempo limite (s):", padrao["timeout_segundos"])

assert padrao["modelo"] == "gemini-3.5-flash-lite"
assert padrao["max_tokens"] == 8192
assert padrao["temperatura"] is None
assert padrao["timeout_segundos"] == 60
assert opcoes_de_geracao(0.2) == {
    "temperature": 0.2,
    "max_output_tokens": 8192
}


definir_ambiente({
    "GEMINI_API_KEY": "chave-ficticia",
    "GEMINI_MODELO": "modelo-ficticio",
    "GEMINI_MAX_TOKENS": "512",
    "GEMINI_TEMPERATURA": "0,7",
    "GEMINI_TIMEOUT_SEGUNDOS": "15"
})

ajustada = carregar_configuracao()

print("\nValores ajustados pelo ambiente")
print("Modelo:", ajustada["modelo"])
print("Limite de tokens:", ajustada["max_tokens"])
print("Temperatura:", ajustada["temperatura"])
print("Tempo limite (s):", ajustada["timeout_segundos"])

assert ajustada["modelo"] == "modelo-ficticio"
assert ajustada["max_tokens"] == 512
assert ajustada["temperatura"] == 0.7
assert ajustada["timeout_segundos"] == 15
assert opcoes_de_geracao(0.2) == {
    "temperature": 0.7,
    "max_output_tokens": 512
}


invalidos = [
    ("Chave ausente", {}),
    ("Chave em branco", {"GEMINI_API_KEY": "   "}),
    (
        "Limite de tokens não numérico",
        {"GEMINI_API_KEY": "chave-ficticia", "GEMINI_MAX_TOKENS": "muitos"}
    ),
    (
        "Limite de tokens igual a zero",
        {"GEMINI_API_KEY": "chave-ficticia", "GEMINI_MAX_TOKENS": "0"}
    ),
    (
        "Temperatura fora do intervalo",
        {"GEMINI_API_KEY": "chave-ficticia", "GEMINI_TEMPERATURA": "5"}
    ),
    (
        "Tempo limite negativo",
        {"GEMINI_API_KEY": "chave-ficticia", "GEMINI_TIMEOUT_SEGUNDOS": "-1"}
    )
]

print("\nConfigurações recusadas")

for titulo, valores in invalidos:
    mensagem = mensagem_de_erro(valores)

    assert mensagem is not None, titulo
    assert "chave-ficticia" not in mensagem

    print(f"{titulo}: {mensagem}")


print("\nTodos os casos tiveram o resultado esperado.")
