# Formato do relatório exportado

Cada relatório aprovado gera dois arquivos em `relatorios/`, com o mesmo nome:

```text
relatorio-<data e hora>-<sessao>.md
relatorio-<data e hora>-<sessao>.json
```

O `.md` é para leitura. O `.json` é o ponto de integração com outros sistemas. O formato atual é o de `versao_formato` 1; qualquer mudança incompatível aumenta esse número.

## Campos do JSON

| Campo | Tipo | Descrição |
|---|---|---|
| `versao_formato` | número | Versão deste formato |
| `gerado_em` | texto | Data e hora locais, ISO 8601 |
| `aplicacao` | texto | Versão da aplicação |
| `prompts` | texto | Versão das instruções enviadas ao modelo |
| `modelo` | texto | Modelo que gerou o relatório |
| `sessao` | texto | Código da entrevista, o mesmo dos registros |
| `entrevista.status` | texto | `concluida` ou `incompleta` |
| `entrevista.perguntas_principais` | número | Perguntas principais respondidas |
| `entrevista.perguntas_esclarecimento` | número | Esclarecimentos respondidos |
| `aprovado` | booleano | Sempre `true`: só relatórios aprovados são exportados |
| `relatorio.oportunidades` | lista | Oportunidades identificadas (pode ser vazia) |
| `relatorio.limitacoes` | lista de textos | O que não pôde ser avaliado |

Cada item de `relatorio.oportunidades`:

| Campo | Tipo |
|---|---|
| `escopo` | `individual`, `departamental` ou `transversal` |
| `area`, `processo_atual`, `contexto`, `tipo_tarefa`, `tipo_ia`, `justificativa_ia`, `fundamentacao`, `beneficio`, `primeiro_passo` | texto não vazio |
| `lacunas`, `dependencias`, `riscos`, `hipoteses` | lista de textos |

## O que não é exportado

As perguntas e respostas da entrevista não entram no arquivo. O arquivo não identifica a pessoa: o único vínculo é o código de sessão, gerado ao acaso.

## Exemplo

```json
{
  "versao_formato": 1,
  "gerado_em": "2026-12-06T20:01:10",
  "aplicacao": "1.1.0",
  "prompts": "2026-12-06",
  "modelo": "gemini-3.5-flash-lite",
  "sessao": "9a89577e",
  "entrevista": {
    "status": "concluida",
    "perguntas_principais": 2,
    "perguntas_esclarecimento": 0
  },
  "aprovado": true,
  "relatorio": {
    "oportunidades": [
      {
        "escopo": "individual",
        "area": "Apoio administrativo",
        "processo_atual": "Os pedidos são reunidos manualmente em uma planilha.",
        "contexto": "A consolidação manual é demorada e gera retrabalho.",
        "tipo_tarefa": "Consolidação de informações",
        "tipo_ia": "Extração e estruturação de texto",
        "justificativa_ia": "Os pedidos chegam em texto livre.",
        "fundamentacao": "Foi relatado retrabalho semanal por erros de digitação.",
        "beneficio": "Menos tempo e menos erros na consolidação.",
        "primeiro_passo": "Testar com pedidos fictícios.",
        "lacunas": ["Volume de pedidos por semana."],
        "dependencias": ["Pedidos em formato digital."],
        "riscos": ["Erros de extração sem conferência."],
        "hipoteses": ["A consolidação pode levar menos tempo."]
      }
    ],
    "limitacoes": ["Não houve informação sobre o nível transversal."]
  }
}
```
