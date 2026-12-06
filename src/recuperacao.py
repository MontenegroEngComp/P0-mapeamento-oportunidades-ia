import time

from google.genai import errors

from tratamento_erros import erro_de_rede
from registro import registrar_evento


def erro_temporario(erro):

    if isinstance(erro, errors.APIError):
        return 500 <= erro.code < 600

    if erro_de_rede(erro):
        return True

    return False


def executar_com_tentativas(funcao, *args, **kwargs):

    max_tentativas = 2

    for tentativa in range(1, max_tentativas + 1):

        try:
            return funcao(*args, **kwargs)

        except Exception as erro:

            formato = isinstance(erro, ValueError)

            if not formato and not erro_temporario(erro):
                raise

            if tentativa == max_tentativas:
                raise

            registrar_evento(
                "nova_tentativa",
                erro=type(erro).__name__
            )

            if formato:
                print(
                    "\nA IA devolveu uma resposta em formato inesperado."
                )
            else:
                print(
                    "\nFalha temporária na comunicação com a IA."
                )

            print("Tentando novamente...")

            time.sleep(2)
