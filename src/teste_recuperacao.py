from recuperacao import executar_com_tentativas


contador = 0


def operacao_simulada():
    global contador

    contador += 1

    print(f"Tentativa número {contador}")

    if contador == 1:
        raise ConnectionError("Falha simulada")

    return "Operação realizada com sucesso!"


resultado = executar_com_tentativas(
    operacao_simulada
)

print(resultado)
