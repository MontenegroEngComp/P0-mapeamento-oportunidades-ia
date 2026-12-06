import builtins
import contextlib
import io
import json
import os
import tempfile
from pathlib import Path

from google.genai import errors

import checkpoint
import configuracao
import recuperacao
import registro
import main


PASTA_TEMPORARIA = Path(tempfile.mkdtemp())

checkpoint.ARQUIVO_CHECKPOINT = PASTA_TEMPORARIA / "entrevista.json"
registro.ARQUIVO_REGISTRO = PASTA_TEMPORARIA / "execucao.log"
configuracao.load_dotenv = lambda: None
recuperacao.time.sleep = lambda segundos: None

RESPOSTA_FICTICIA = (
    "Consolido toda semana os pedidos fictícios da equipe "
    "em uma planilha e isso gera retrabalho."
)

ANALISE_SUFICIENTE = json.dumps({
    "processo": "Consolidação semanal de pedidos",
    "problema": "Retrabalho na consolidação manual",
    "objetivo": "Reduzir o tempo de consolidação",
    "informacoes_suficientes": True,
    "lacunas": [],
    "nivel_individual": True,
    "nivel_organizacional": True,
    "situacao_individual": "investigado",
    "situacao_organizacional": "investigado"
})

RELATORIO = json.dumps({
    "oportunidades": [
        {
            "escopo": "individual",
            "area": "Apoio administrativo",
            "contexto": "A consolidação manual de pedidos é demorada.",
            "tipo_tarefa": "Consolidação de informações",
            "tipo_ia": "Extração e sumarização",
            "justificativa_ia": "A tarefa é repetitiva.",
            "beneficio": "Menos retrabalho."
        }
    ],
    "limitacoes": []
})


class RespostaSimulada:
    def __init__(self, texto):
        self.text = texto


class ModelosSimulados:
    def __init__(self, roteiro):
        self.roteiro = list(roteiro)
        self.chamadas = []
        self.modelos = []
        self.configuracoes = []

    def generate_content(self, model, contents, config):
        self.chamadas.append(contents)
        self.modelos.append(model)
        self.configuracoes.append(config)

        item = self.roteiro.pop(0)

        if isinstance(item, Exception):
            raise item

        return RespostaSimulada(item)


class ClienteSimulado:
    def __init__(self, roteiro):
        self.models = ModelosSimulados(roteiro)


def erro_da_api(codigo, mensagem):
    return errors.APIError(
        codigo,
        {
            "error": {
                "code": codigo,
                "message": mensagem
            }
        }
    )


VARIAVEIS_OPCIONAIS = (
    "GEMINI_MODELO",
    "GEMINI_MAX_TOKENS",
    "GEMINI_TEMPERATURA",
    "GEMINI_TIMEOUT_SEGUNDOS"
)

ultimo_cliente = None


def executar(entradas, roteiro, chave="chave-ficticia", ambiente=None):
    global ultimo_cliente

    for nome in VARIAVEIS_OPCIONAIS:
        os.environ.pop(nome, None)

    os.environ.update(ambiente or {})

    checkpoint.excluir_checkpoint()

    main.entrevista.clear()
    main.entrevista.update({
        "perguntas_principais": 0,
        "perguntas_esclarecimento": 0,
        "historico": [],
        "informacoes": {
            "individual": [],
            "departamental": [],
            "transversal": []
        },
        "status": "em_andamento"
    })

    os.environ["GEMINI_API_KEY"] = chave

    cliente = ClienteSimulado(roteiro)
    ultimo_cliente = cliente
    main.criar_cliente = lambda configuracao: cliente

    fila = list(entradas)

    def entrada_simulada(texto=""):
        print(texto)

        if not fila:
            raise EOFError

        return fila.pop(0)

    original = builtins.input
    builtins.input = entrada_simulada
    saida = io.StringIO()

    try:
        with contextlib.redirect_stdout(saida):
            try:
                main.iniciar_entrevista()
            except EOFError:
                pass

    finally:
        builtins.input = original

    return saida.getvalue(), cliente.models.chamadas


def estado_salvo():
    dados = checkpoint.carregar_checkpoint()

    if dados is None:
        return None

    return (
        dados["fase"],
        dados["entrevista"]["perguntas_principais"],
        len(dados["entrevista"]["historico"])
    )


def conferir(titulo, saida, mensagem):
    assert mensagem in saida, titulo

    print(f"\n{titulo}")
    print("Mensagem observada:", mensagem)


saida, chamadas = executar(["", "   "], [])

conferir(
    "Entrada vazia",
    saida,
    "A resposta não pode estar vazia. Tente novamente."
)
assert chamadas == []
assert estado_salvo() == ("aguardando_resposta", 0, 0)


saida, chamadas = executar(
    [RESPOSTA_FICTICIA],
    [ANALISE_SUFICIENTE, RELATORIO]
)

conferir(
    "Fluxo normal com respostas simuladas",
    saida,
    "Relatório apresentado com sucesso."
)
assert "A consolidação manual de pedidos é demorada." in saida
assert len(chamadas) == 2
assert estado_salvo() is None


saida, chamadas = executar([RESPOSTA_FICTICIA], [], chave="")

conferir(
    "Credencial ausente",
    saida,
    "A chave de acesso não foi configurada."
)
assert chamadas == []
assert estado_salvo() is None


falhas = [
    (
        "Credencial inválida",
        [erro_da_api(400, "API key not valid.")],
        "Falha de autenticação. Verifique a API key.",
        1
    ),
    (
        "Modelo configurado inexistente",
        [erro_da_api(404, "Model not found.")],
        "O modelo solicitado não foi encontrado. Verifique GEMINI_MODELO.",
        1
    ),
    (
        "Serviço indisponível",
        [
            erro_da_api(503, "Unavailable."),
            erro_da_api(503, "Unavailable.")
        ],
        "O serviço de IA está indisponível. Tente novamente mais tarde.",
        2
    ),
    (
        "Falha de comunicação",
        [ConnectionError(), ConnectionError()],
        "Falha ou demora na conexão com o serviço.",
        2
    ),
    (
        "Timeout",
        [TimeoutError(), TimeoutError()],
        "Falha ou demora na conexão com o serviço.",
        2
    ),
    (
        "Resposta vazia",
        [""],
        "O serviço de IA devolveu uma resposta vazia ou em formato inesperado.",
        1
    ),
    (
        "Formato inesperado",
        ["isto não é um JSON"],
        "O serviço de IA devolveu uma resposta vazia ou em formato inesperado.",
        1
    ),
    (
        "Campos ausentes na resposta",
        ['{"processo": "Consolidação"}'],
        "O serviço de IA devolveu uma resposta vazia ou em formato inesperado.",
        1
    )
]

for titulo, roteiro, mensagem, chamadas_esperadas in falhas:
    saida, chamadas = executar([RESPOSTA_FICTICIA], roteiro)

    conferir(titulo, saida, mensagem)

    assert "Sua resposta permanece no checkpoint." in saida
    assert "Relatório apresentado com sucesso." not in saida
    assert "Traceback" not in saida
    assert len(chamadas) == chamadas_esperadas
    assert estado_salvo() == ("processando_resposta", 1, 1)


saida, chamadas = executar(
    [RESPOSTA_FICTICIA],
    [ANALISE_SUFICIENTE, '{"oportunidades": "nenhuma"}']
)

conferir(
    "Relatório em formato inesperado",
    saida,
    "A geração não foi concluída. O checkpoint foi preservado."
)
assert "=== MAPEAMENTO DE OPORTUNIDADES DE IA ===" not in saida
assert estado_salvo() == ("gerando_relatorio", 1, 1)


saida, chamadas = executar(
    [RESPOSTA_FICTICIA],
    [],
    ambiente={"GEMINI_MAX_TOKENS": "muitos"}
)

conferir(
    "Configuração inválida",
    saida,
    "GEMINI_MAX_TOKENS deve ser um número inteiro maior que zero."
)
assert chamadas == []
assert estado_salvo() is None


saida, chamadas = executar(
    [RESPOSTA_FICTICIA],
    [ANALISE_SUFICIENTE, RELATORIO],
    ambiente={
        "GEMINI_MODELO": "modelo-ficticio",
        "GEMINI_MAX_TOKENS": "512",
        "GEMINI_TEMPERATURA": "0.7"
    }
)

conferir(
    "Parâmetros ajustados pelo ambiente chegam à solicitação",
    saida,
    "Relatório apresentado com sucesso."
)
assert ultimo_cliente.models.modelos == ["modelo-ficticio"] * 2
assert all(
    opcoes.max_output_tokens == 512 and opcoes.temperature == 0.7
    for opcoes in ultimo_cliente.models.configuracoes
)


DADO_FICTICIO = "exemplo@dominio.com"

saida, chamadas = executar(
    ["O contato é " + DADO_FICTICIO, RESPOSTA_FICTICIA],
    [ANALISE_SUFICIENTE, RELATORIO],
    chave="chave-ficticia-secreta"
)

conferir(
    "Resposta recusada pela triagem e reformulada",
    saida,
    "Possíveis dados sensíveis: e-mail"
)
assert len(chamadas) == 2
assert all(DADO_FICTICIO not in chamada for chamada in chamadas)
assert "Relatório apresentado com sucesso." in saida


registros = registro.ARQUIVO_REGISTRO.read_text(encoding="utf-8")

for evento in (
    "inicio",
    "resposta_recusada categorias=email",
    "resposta_registrada",
    "analise_concluida decisao=encerrar",
    "relatorio_apresentado oportunidades=1",
    "nova_tentativa erro=APIError",
    "falha etapa=analise erro=APIError codigo=503",
    "configuracao_invalida"
):
    assert evento in registros, evento

for proibido in (
    "chave-ficticia",
    DADO_FICTICIO,
    RESPOSTA_FICTICIA,
    "Consolidação"
):
    assert proibido not in registros, proibido

print("\nRegistros de execução")
print("Eventos gravados sem chave, respostas ou conteúdo do relatório.")


checkpoint.excluir_checkpoint()

print("\nTodos os cenários tiveram o resultado esperado.")
print("Nenhuma chamada real ao modelo foi feita.")
