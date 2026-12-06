from privacidade import (
    identificar_dados_sensiveis,
    resposta_exige_revisao
)


exemplos = [
    ("Organizo relatórios semanais manualmente.", []),

    ("O contato é exemplo@dominio.com.", ["email"]),

    ("O telefone fictício é (85) 99999-9999.", ["telefone"]),

    ("A senha: exemplo123 precisa ser alterada.", ["credencial"]),

    ("O sistema está em https://exemplo.com.", ["url"]),

    ("O custo estimado é R$ 1.500,00.", ["valor_monetario"]),

    ("Recebo solicitações repetitivas no departamento.", []),

    ("O CPF fictício é 000.000.000-00.", ["cpf"])
]


for numero, (texto, esperado) in enumerate(exemplos, start=1):
    categorias = identificar_dados_sensiveis(texto)

    print(f"\nExemplo {numero}")
    print("Categorias detectadas:", categorias)

    if resposta_exige_revisao(texto):
        print("Resultado: revisão necessária.")
    else:
        print("Resultado: nenhum padrão detectado.")

    assert categorias == esperado
    assert resposta_exige_revisao(texto) == bool(esperado)


print("\nTodos os exemplos tiveram o resultado esperado.")
