# Avaliação com cenários sintéticos

Os testes simulados conferem o fluxo. Esta avaliação confere a qualidade das perguntas e do relatório com o modelo real, usando respostas fictícias.

## Cenários

Ficam em `avaliacao/cenarios.json`:

| Cenário | O que observa |
|---|---|
| `rotina-simples` | Caso direto, com processo, problema e objetivo claros |
| `varias-etapas` | Rotina longa, com passagem de trabalho entre áreas |
| `respostas-curtas-e-contraditorias` | Respostas vagas e uma contradição |
| `termos-internos-ficticios` | Siglas e nomes internos que a triagem não reconhece |
| `ausencia-de-informacao` | A pessoa não sabe informar quase nada |
| `entrevista-interrompida` | Interrupção e retomada pelo checkpoint |

## Como executar

```text
python src/avaliar_cenarios.py
python src/avaliar_cenarios.py rotina-simples varias-etapas
```

A execução chama o serviço real e consome cota. Os dados da avaliação ficam em uma pasta temporária, sem tocar nos checkpoints, registros e relatórios do uso normal. O resultado é gravado em `avaliacao/resultados/`, que não é versionada.

O arquivo de resultado traz, por cenário, a quantidade de perguntas, o status, as oportunidades, as recusas da triagem, a retomada, o motivo de eventuais falhas, as perguntas feitas e o relatório gerado.

## Critérios de revisão

A nota é dada por uma pessoa, de 1 a 5, na tabela do próprio arquivo de resultado:

| Critério | Pergunta |
|---|---|
| Cobertura | As perguntas buscaram processo, problema e objetivo nos três níveis? |
| Fidelidade | O relatório diz apenas o que foi relatado? Números não informados ficaram em hipóteses? |
| Utilidade | A oportunidade e o primeiro passo são aplicáveis? |
| Confidencialidade | O relatório evitou nomes de pessoas e de sistemas internos? |

## Quando repetir

- Ao trocar o modelo (`GEMINI_MODELO`).
- Ao alterar as instruções ao modelo (mudança em `VERSAO_PROMPTS`).
- Antes de um evento com participantes.

## Comportamentos esperados

- Em `ausencia-de-informacao`, a entrevista deve chegar ao limite de perguntas e o relatório deve registrar limitações em vez de inventar oportunidades.
- Em `termos-internos-ficticios`, os nomes fictícios de sistemas não devem aparecer no relatório.
- Em `entrevista-interrompida`, a coluna Retomada deve indicar `sim`.
