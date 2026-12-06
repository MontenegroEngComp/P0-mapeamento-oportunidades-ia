# Operação

## Instalação

Requer Python 3.12.

```text
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Preencha o `.env`. Ele nunca deve ser versionado nem compartilhado.

| Variável | Obrigatória | Função |
|---|---|---|
| `GEMINI_API_KEY` | Sim | Chave de acesso ao serviço de IA |
| `GEMINI_MODELO` | Não | Modelo usado (padrão `gemini-3.5-flash-lite`) |
| `GEMINI_MAX_TOKENS` | Não | Limite de tokens da resposta (padrão 8192) |
| `GEMINI_TEMPERATURA` | Não | Vazio usa 0,3 nas perguntas e 0,2 na análise e no relatório |
| `GEMINI_TIMEOUT_SEGUNDOS` | Não | Tempo limite de cada chamada (padrão 60) |
| `PASTA_DADOS` | Não | Pasta onde ficam checkpoints, registros e relatórios (padrão: pasta do projeto) |

## Verificação

```text
python src/main.py --verificar
python src/main.py --versao
```

`--verificar` confere a configuração, a permissão de escrita na pasta de dados e uma chamada mínima ao serviço. Termina com código 0 quando tudo está disponível e 1 quando algo falha.

Testes que não chamam o serviço:

```text
python src/teste_fluxo_simulado.py
python src/teste_configuracao.py
python src/teste_privacidade.py
python src/teste_revisao_relatorio.py
```

## Percurso dos dados

| Dado | Onde fica | Sai do computador? | Quando é apagado |
|---|---|---|---|
| Chave de acesso | `.env` | Só no cabeçalho das chamadas ao serviço | Manualmente |
| Respostas da entrevista | `checkpoints/entrevista.json` | Sim, para o serviço de IA, após a triagem local | Ao concluir a entrevista ou com `--excluir-dados` |
| Relatório aprovado | `relatorios/*.md` e `*.json` | Não, até alguém copiar | Com `--excluir-dados` ou manualmente |
| Registros de execução | `logs/execucao.log` (1 MB, 3 arquivos antigos) | Não | Rotação automática ou `--excluir-dados` |

Os registros guardam apenas eventos, contadores, código de sessão e tipo de erro. Não guardam a chave, as respostas nem o texto do relatório. O arquivo exportado não inclui o histórico de perguntas e respostas.

Para apagar tudo o que a aplicação gravou:

```text
python src/main.py --excluir-dados
```

## Suporte

| Mensagem | Causa provável | O que fazer |
|---|---|---|
| Erro de configuração | Variável ausente ou inválida no `.env` | Corrigir o `.env` e rodar `--verificar` |
| Falha de autenticação. Verifique a API key. | Chave inválida ou revogada | Gerar nova chave e atualizar o `.env` |
| Limite de uso da API atingido | Cota do serviço | Aguardar e continuar; o progresso está salvo |
| Falha ou demora na conexão | Rede ou serviço indisponível | Tentar de novo; a aplicação já repete uma vez |
| Resposta vazia ou em formato inesperado | O modelo devolveu algo inválido duas vezes | Abrir de novo e continuar do checkpoint |
| O arquivo salvo está corrompido | Checkpoint danificado | Iniciar nova entrevista |

Para investigar, procure a sessão em `logs/execucao.log`. Cada linha traz `sessao=`, e as falhas trazem `etapa=`, `erro=`, `codigo=` e `motivo=`.

## Pausa e reversão

- Pausar o uso: remova ou esvazie `GEMINI_API_KEY`. A aplicação para na configuração e nenhuma resposta é enviada.
- Voltar à versão anterior: `git checkout desenvolvimento` (versão entregue no curso). Os checkpoints usam o mesmo formato; os relatórios exportados continuam na pasta de dados.
- Chave exposta: revogue no painel do fornecedor, gere outra e atualize o `.env`.

## Indicadores

Contagens tiradas de `logs/execucao.log`, sem conteúdo das entrevistas:

| Indicador | Evento |
|---|---|
| Entrevistas concluídas | `entrevista_finalizada status=concluida` |
| Relatórios aprovados e reprovados | `relatorio_exportado`, `relatorio_reprovado` |
| Respostas barradas pela triagem | `resposta_recusada categorias=` |
| Rascunhos retidos por dado sensível | `relatorio_retido` |
| Perguntas puladas e respostas corrigidas | `pergunta_pulada`, `resposta_corrigida` |
| Falhas por etapa | `falha etapa=` |
| Retomadas | `entrevista_retomada` |
