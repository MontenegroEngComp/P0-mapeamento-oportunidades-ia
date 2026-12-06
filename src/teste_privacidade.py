from privacidade import (
    identificar_dados_sensiveis,
    resposta_exige_revisao
)


exemplos = [
    "Organizo relatórios semanais manualmente.",

    "O contato é exemplo@dominio.com.",

    "O telefone fictício é (85) 99999-9999.",

    "A senha: exemplo123 precisa ser alterada.",

    "O sistema está em https://exemplo.com.",

    "O custo estimado é R$ 1.500,00.",

    "Recebo solicitações repetitivas no departamento."
]


for numero, texto in enumerate(exemplos, start=1):
    categorias = identificar_dados_sensiveis(texto)

    print(f"\nExemplo {numero}")
    print("Categorias detectadas:", categorias)

    if resposta_exige_revisao(texto):
        print("Resultado: revisão necessária.")
    else:
        print("Resultado: nenhum padrão detectado.")
