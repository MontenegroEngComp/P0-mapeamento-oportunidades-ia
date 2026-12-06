from main import identificar_comando

exemplos = [
    "gerar relatório",
    "GERAR RELATÓRIO",
    "gerar relatorio",
    "  Gerar Relatório  ",
    "Meu trabalho envolve relatórios."
]

for exemplo in exemplos:
    print(
        repr(exemplo),
        "->",
        identificar_comando(exemplo)
    )
