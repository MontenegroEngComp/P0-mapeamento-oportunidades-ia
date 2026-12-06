import json
from google.genai import types

from configuracao import (
    modelo_configurado,
    opcoes_de_geracao
)


def gerar_relatorio(cliente, historico):

    instrucoes = """
    Você é especialista em mapear oportunidades de
    aplicação de inteligência artificial.

    Produza um relatório baseado EXCLUSIVAMENTE
    nas informações fornecidas na entrevista.

    REGRAS:
    - Identifique uma ou mais oportunidades reais.
    - Não invente problemas, necessidades ou benefícios.
    - Use descrições impessoais e genéricas.
    - Não inclua nomes de pessoas, clientes,
      fornecedores ou sistemas proprietários.
    - Não inclua credenciais, valores ou
      informações confidenciais.
    - Não inclua conteúdo de projetos específicos.
    - Descreva tipos de tarefa, nunca dados reais.
    - Para cada oportunidade, escreva um contexto
      de 2 a 4 frases.
    - Justifique o tipo de IA recomendado.
    - Considere os níveis individual,
      departamental e transversal.
    - Se não houver informação suficiente
      para algum nível, informe essa limitação.
    - Se nenhuma oportunidade for identificada,
      devolva uma lista vazia.

    Retorne SOMENTE um JSON contendo:
    "oportunidades": lista de objetos com os campos
       escopo, area, contexto, tipo_tarefa,
       tipo_ia, justificativa_ia, beneficio
    "limitacoes": lista de textos.
    """

    resposta = cliente.models.generate_content(
        model=modelo_configurado(),
        contents=json.dumps(
            historico,
            ensure_ascii=False
        ),
        config=types.GenerateContentConfig(
            system_instruction=instrucoes,
            response_mime_type="application/json",
            **opcoes_de_geracao(0.2)
        )
    )

    if not resposta.text:
        raise ValueError("Relatório vazio.")

    relatorio = json.loads(resposta.text)

    if not isinstance(relatorio, dict):
        raise ValueError("Formato de relatório inválido.")

    if not isinstance(relatorio.get("oportunidades"), list):
        raise ValueError("Lista de oportunidades inválida.")

    if not isinstance(relatorio.get("limitacoes"), list):
        raise ValueError("Lista de limitações inválida.")

    campos = {
        "escopo", "area", "contexto",
        "tipo_tarefa", "tipo_ia",
        "justificativa_ia", "beneficio"
    }

    for oportunidade in relatorio["oportunidades"]:
        if not isinstance(oportunidade, dict):
            raise ValueError("Oportunidade inválida.")

        if not campos.issubset(oportunidade):
            raise ValueError("Oportunidade incompleta.")

        if not all(
            isinstance(oportunidade[campo], str)
            for campo in campos
        ):
            raise ValueError("Campo de oportunidade inválido.")

    return relatorio
