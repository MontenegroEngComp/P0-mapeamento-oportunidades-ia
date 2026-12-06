# Versão para uso na empresa

Esta pasta documenta a evolução do Mapeamento Inteligente de Oportunidades de IA para uso no trabalho. A versão acadêmica (P0) está preservada na branch `desenvolvimento`; a evolução acontece na branch `empresarial`.

## Origem

A aplicação nasceu de uma necessidade real: em palestras e aulas, cada participante deveria responder a perguntas feitas por uma IA e receber um relatório mostrando onde a IA pode ajudar na vida e no trabalho. O processo antigo era manual: copiar um prompt, colar em uma IA externa e levar a resposta para a plataforma da empresa. Esta aplicação substitui esse copiar e colar por um fluxo único que gera as perguntas, interpreta as respostas e produz o relatório.

## Documentos

| Documento | Para quem | Conteúdo |
|---|---|---|
| [uso.md](uso.md) | Quem responde à entrevista | Como iniciar, comandos, aprovação do relatório |
| [operacao.md](operacao.md) | Quem instala e dá suporte | Instalação, verificação, dados gravados, suporte, pausa e reversão, indicadores |
| [exportacao.md](exportacao.md) | Quem integra com a plataforma | Formato do arquivo JSON exportado |
| [avaliacao.md](avaliacao.md) | Quem valida a qualidade | Cenários sintéticos e critérios de revisão |
| [decisoes-da-empresa.md](decisoes-da-empresa.md) | Gestão | O que precisa ser decidido antes do uso com dados reais |

## Diagnóstico

Ponto de partida: commit `02c6647` (branch `desenvolvimento`, versão entregue no curso).

| Lacuna encontrada | Gravidade | Situação |
|---|---|---|
| Relatório só aparecia na tela, sem arquivo para guardar ou integrar | Alta | Resolvida: exportação em Markdown e JSON após aprovação |
| Nenhuma revisão humana antes de o relatório sair | Alta | Resolvida: aprovação explícita, até 3 versões |
| Texto da pessoa podia tentar dar ordens ao modelo | Alta | Resolvida: regra nos três prompts e bloqueio na triagem |
| Relatório sem base explícita, riscos ou hipóteses | Média | Resolvida: processo atual, fundamentação, lacunas, dependências, riscos, hipóteses e primeiro passo |
| Modelo podia devolver formato inválido e encerrar a geração | Média | Resolvida: esquema de saída e nova tentativa automática |
| Dados gravados sempre dentro da pasta do código | Média | Resolvida: variável `PASTA_DADOS` |
| Registros cresciam sem limite e sem identificar a entrevista | Média | Resolvida: rotação (1 MB, 3 arquivos) e campo `sessao` |
| Não havia como corrigir uma resposta nem pular uma pergunta | Média | Resolvida: comandos `corrigir`, `pular` e `ajuda` |
| Não havia verificação da instalação nem exclusão dos dados | Média | Resolvida: `--verificar`, `--excluir-dados`, `--versao` |
| Qualidade avaliada apenas por testes de fluxo | Média | Resolvida em parte: cenários sintéticos; a nota depende de revisão humana |
| Uso somente pelo terminal, uma pessoa por vez | Alta | Aberta: a integração com a plataforma depende de decisões da empresa |
| Triagem não reconhece nomes de pessoas, clientes ou sistemas | Média | Aberta: mitigada por instruções ao modelo, aprovação e checklist |
| Respostas são enviadas a um serviço externo de IA | Alta | Aberta: depende da política de dados e do contrato com o fornecedor |

## Limites desta versão

- Funciona no terminal, para uma pessoa por vez, em um computador. Não é ainda um serviço dentro da plataforma.
- O relatório é uma sugestão a ser revisada por uma pessoa. Não substitui a análise de quem conhece a área.
- Todos os testes foram feitos com dados fictícios.
