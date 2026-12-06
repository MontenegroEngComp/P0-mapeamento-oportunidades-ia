from formatacao import formatar_relatorio

relatorio = {
    "oportunidades": [],
    "limitacoes": [
        "As respostas não permitiram identificar "
        "um processo e uma dificuldade específicos."
    ]
}

print(formatar_relatorio(relatorio))
