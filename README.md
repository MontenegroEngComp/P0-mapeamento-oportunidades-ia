# Mapeamento Inteligente de Oportunidades de IA

Projeto P0 do curso de IA do Instituto Hardware.

Aplicação Python de terminal que usa o Gemini para conduzir uma entrevista sobre rotinas de trabalho e sintetizar oportunidades de aplicação de IA. As perguntas são adaptadas às respostas anteriores; o Python controla o fluxo, os limites e as validações. A entrevista gera um relatório e pode ser retomada a partir de um checkpoint.

Vídeo de demonstração: link a incluir após a publicação no YouTube.

## Problema

Uma pessoa que quer usar IA no trabalho precisa transformar uma descrição solta da própria rotina em uma lista de oportunidades concretas, porque normalmente não sabe por onde começar nem quais tarefas valem o esforço. Um levantamento desses costuma depender de um especialista fazendo perguntas, uma a uma, até entender o processo, o problema e o objetivo.

## Público

Profissionais de qualquer área e equipes que estão começando a mapear onde a IA pode ajudar, sem conhecimento técnico prévio. Quem responde à entrevista só precisa descrever o próprio trabalho.

## Por que usar um LLM

- As respostas são texto livre. Identificar nelas o processo, o problema e o objetivo exige interpretação de linguagem, e não há regra fixa que cubra as formas como alguém descreve o próprio trabalho.
- A pergunta seguinte depende do que a pessoa acabou de dizer. Um questionário fixo faria as mesmas perguntas para todos e não aprofundaria respostas vagas.
- O relatório final é uma síntese em linguagem natural do que foi dito.

O que pode ser resolvido com regra fixa ficou no Python: limites de perguntas, decisão de encerrar, validação do JSON, triagem de dados sensíveis, checkpoint e formatação.

## Como funciona

1. A aplicação faz uma pergunta inicial e lê a resposta no terminal.
2. Cada resposta passa por uma triagem local de dados sensíveis antes de ser registrada.
3. O modelo analisa o histórico e devolve um JSON com processo, problema, objetivo e lacunas. O Python valida esse JSON e decide o próximo passo.
4. A entrevista faz até 6 perguntas principais e até 4 esclarecimentos. Ela termina antes quando as informações são suficientes.
5. Ao final, o modelo gera o relatório, que é revisado e exibido no terminal com um checklist de confidencialidade.

O progresso é salvo em `checkpoints/entrevista.json` a cada passo. Se a execução for interrompida, a próxima execução oferece continuar de onde parou.

## Ambiente

| Item | Versão validada |
|---|---|
| Python | 3.12.10 |
| `google-genai` | 3.7.0 |
| `python-dotenv` | 1.2.4 |

As dependências estão declaradas em `requirements.txt`, com as versões fixadas. Também é necessária uma chave de API do Gemini, criada no Google AI Studio.

## Instalação

No Windows (PowerShell):

```powershell
git clone https://github.com/MontenegroEngComp/P0-mapeamento-oportunidades-ia.git
cd P0-mapeamento-oportunidades-ia
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

No Linux ou macOS:

```bash
git clone https://github.com/MontenegroEngComp/P0-mapeamento-oportunidades-ia.git
cd P0-mapeamento-oportunidades-ia
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Configuração do acesso

A chave fica fora do código, em um arquivo `.env` que o Git ignora.

1. Copie o modelo:

   ```powershell
   Copy-Item .env.example .env
   ```

   No Linux ou macOS: `cp .env.example .env`

2. Abra o `.env` e preencha a chave:

   ```
   GEMINI_API_KEY=sua-chave-aqui
   ```

As outras variáveis são opcionais e ajustam o comportamento do modelo sem alterar o código:

| Variável | Obrigatória | Valor padrão | Para que serve |
|---|---|---|---|
| `GEMINI_API_KEY` | Sim | — | Chave de acesso ao Gemini |
| `GEMINI_MODELO` | Não | `gemini-3.5-flash-lite` | Modelo usado na entrevista, na análise e no relatório |
| `GEMINI_MAX_TOKENS` | Não | `8192` | Limite de tokens de cada resposta do modelo |
| `GEMINI_TEMPERATURA` | Não | vazio | Número entre 0 e 2. Vazio mantém 0,3 nas perguntas e 0,2 na análise e no relatório |
| `GEMINI_TIMEOUT_SEGUNDOS` | Não | `60` | Tempo máximo de espera por resposta |

Um valor inválido é recusado ao iniciar, com uma mensagem que cita a variável. As variáveis também podem ser definidas no terminal, só para uma execução:

```powershell
$env:GEMINI_MAX_TOKENS = "4096"
python src/main.py
```

Nunca envie o `.env` para o repositório nem cole a chave em mensagens, capturas de tela ou vídeos.

## Execução

Na raiz do projeto, com o ambiente virtual ativado:

```powershell
python src/main.py
```

Durante a entrevista:

- Responda em termos genéricos, sem nomes de pessoas, clientes ou sistemas.
- Digite `gerar relatório` para pedir o relatório antes do fim. Ele só é gerado se as informações já forem suficientes.
- Pressione `Ctrl + C` para interromper. O progresso fica salvo.
- Para retomar, execute o mesmo comando e responda `s` à pergunta `Deseja continuar de onde parou? (s/n)`.
- Digite `ajuda` para ver os comandos, `corrigir` para refazer a resposta anterior e `pular` quando não souber informar.

O relatório é exibido no terminal ao final da entrevista. Se você o aprovar, ele é gravado em `relatorios/` em Markdown e em JSON.

Outros comandos:

```powershell
python src/main.py --verificar
python src/main.py --versao
python src/main.py --excluir-dados
```

## Versão para uso na empresa

Esta branch evolui a versão entregue no curso para uso no trabalho: aprovação e exportação do relatório, pasta de dados configurável (`PASTA_DADOS`), verificação da instalação, exclusão dos dados locais e avaliação com cenários sintéticos. A documentação está em [docs/empresarial/](docs/empresarial/README.md).

## Exemplo de entrada e saída

Os dados abaixo são fictícios. O texto das perguntas e do relatório varia a cada execução, porque é gerado pelo modelo.

```text
=== MAPEAMENTO INTELIGENTE DE IA ===
Não informe dados pessoais ou confidenciais.
Descreva as situações de trabalho em termos genéricos.
A triagem automática não reconhece nomes de pessoas, clientes ou sistemas: confira antes de enviar.
Digite 'gerar relatório' para solicitar o relatório.

Qual atividade da sua rotina profissional consome mais tempo ou gera mais dificuldades?
> Toda semana consolido manualmente os pedidos fictícios da equipe em uma planilha. Isso consome muitas horas e gera retrabalho por erros de digitação. Gostaria de reduzir esse tempo e os erros.

Analisando as informações...
Decisão: continuar
Quais são os principais gargalos enfrentados pelo seu departamento na gestão desses pedidos?
> No departamento, o repasse de pedidos entre a equipe de atendimento e a de compras se perde em mensagens soltas, e o objetivo seria ter um resumo único e confiável.

Analisando as informações...
Decisão: encerrar

=== ENTREVISTA FINALIZADA ===
Perguntas principais: 2
Esclarecimentos: 0
Status: concluida

=== GERANDO RELATÓRIO ===

=== MAPEAMENTO DE OPORTUNIDADES DE IA ===

--- OPORTUNIDADE 1 ---

Escopo: individual
Área ou função: Operações
Contexto da necessidade:
A consolidação manual de pedidos em planilhas consome muitas horas semanais dos profissionais. Esse processo repetitivo é suscetível a erros de digitação e gera necessidade de retrabalho constante.
Tipo de tarefa: Consolidação e digitação de dados
Tipo de IA: Automação de Processos com Inteligência e Processamento de Linguagem Natural
Justificativa da IA:
Capaz de extrair e unificar informações de diferentes fontes automaticamente, eliminando a digitação manual e reduzindo a taxa de erros humanos.
Benefício esperado: Redução do tempo dedicado a tarefas repetitivas e diminuição de erros de digitação.

(...)

=== LIMITAÇÕES ===
- Não há informações suficientes para identificar oportunidades no nível transversal.

=== CHECKLIST DE CONFIDENCIALIDADE ===
[ ] Não há nomes de pessoas
[ ] Não há nomes de sistemas, clientes ou fornecedores
[ ] Não há valores, credenciais ou dados sigilosos
[ ] Nenhuma descrição identifica uma pessoa pelo contexto
[ ] Posso enviar com segurança

ATENÇÃO: o checklist deve ser confirmado pelo usuário antes de compartilhar o relatório.

Relatório apresentado com sucesso.
```

Exemplo de resposta recusada pela triagem local:

```text
> O contato é exemplo@dominio.com.

A resposta não foi registrada.
Possíveis dados sensíveis: e-mail
Reformule em termos genéricos, sem esses detalhes.
```

## Erros tratados

Em todos os casos a aplicação mostra uma mensagem compreensível e encerra de forma controlada, sem exibir a exceção bruta. A resposta já registrada continua no checkpoint.

| Situação | Mensagem |
|---|---|
| Entrada vazia | `A resposta não pode estar vazia. Tente novamente.` |
| Chave ausente | `A chave de acesso não foi configurada. Copie .env.example para .env e preencha GEMINI_API_KEY.` |
| Chave inválida | `Falha de autenticação. Verifique a API key.` |
| Configuração inválida | `GEMINI_MAX_TOKENS deve ser um número inteiro maior que zero.` (ou a variável correspondente) |
| Modelo configurado inexistente | `O modelo solicitado não foi encontrado. Verifique GEMINI_MODELO.` |
| Limite de uso atingido | `Limite de uso da API atingido. Tente novamente quando a quota estiver disponível.` |
| Serviço indisponível | `O serviço de IA está indisponível. Tente novamente mais tarde.` |
| Falha de comunicação ou tempo limite | `Falha ou demora na conexão com o serviço.` |
| Resposta vazia ou em formato inesperado | `O serviço de IA devolveu uma resposta vazia ou em formato inesperado.` |
| Checkpoint corrompido | `O arquivo salvo está corrompido ou incompleto.` |

Falhas temporárias (serviço indisponível, comunicação e tempo limite) são repetidas uma vez antes de a mensagem aparecer.

## Testes

Os testes são scripts executados a partir da raiz do projeto. Cada um imprime o que verificou.

### Testes locais e simulados

Não precisam de chave nem de internet. O modelo é substituído por respostas e erros simulados.

| Comando | O que verifica |
|---|---|
| `python src/teste_fluxo_simulado.py` | Fluxo completo com cliente simulado: entrada vazia, fluxo normal, chave ausente, chave inválida, modelo inexistente, serviço indisponível, falha de comunicação, tempo limite, resposta vazia, formato inesperado, configuração inválida, parâmetros na solicitação, triagem e registros |
| `python src/teste_configuracao.py` | Valores padrão, valores ajustados pelo ambiente e configurações recusadas |
| `python src/teste_privacidade.py` | Triagem de e-mail, telefone, CPF, endereço de site, credencial e valor monetário |
| `python src/teste_revisao_relatorio.py` | Triagem do relatório antes da exibição |
| `python src/teste_decisao.py` | Decisão entre continuar, esclarecer e encerrar |
| `python src/teste_comando.py` | Reconhecimento do comando `gerar relatório` |
| `python src/teste_erros.py` | Classificação dos erros em mensagens |
| `python src/teste_recuperacao.py` | Nova tentativa em falhas temporárias |
| `python src/teste_formatacao_vazia.py` | Formatação de um relatório sem oportunidades |
| `python src/teste_checkpoint.py` e `python src/teste_estados.py` | Gravação e leitura do checkpoint |

`teste_checkpoint.py` e `teste_estados.py` usam o arquivo `checkpoints/entrevista.json` e o apagam ao final. Não os execute com uma entrevista em andamento.

### Testes reais

Fazem chamadas ao Gemini. Precisam do `.env` configurado e consomem a cota da chave.

| Comando | O que verifica |
|---|---|
| `python src/teste_gemini.py` | Carregamento da chave e primeira chamada ao modelo |
| `python src/teste_entrevistador.py` | Geração de uma pergunta |
| `python src/teste_historico.py` | Pergunta a partir de um histórico |
| `python src/teste_analise.py` | Análise estruturada de um histórico fictício |
| `python src/teste_relatorio.py` | Geração de um relatório |
| `python src/teste_formatacao.py` | Geração e formatação de um relatório |
| `python src/main.py` | Entrevista completa |

## Organização do código

| Responsabilidade | Onde fica |
|---|---|
| Captura e validação da entrada | `receber_resposta` e `identificar_comando` em `src/main.py`; `src/privacidade.py` |
| Carregamento da configuração | `src/configuracao.py` |
| Preparação da solicitação | `preparar_historico` e `gerar_pergunta` em `src/main.py`; instruções em `src/analise.py` e `src/relatorio.py` |
| Chamada ao modelo | `criar_cliente` e `gerar_pergunta` em `src/main.py`; `analisar_entrevista` em `src/analise.py`; `gerar_relatorio` em `src/relatorio.py` |
| Tratamento da resposta | Validações em `src/analise.py` e `src/relatorio.py`; `src/decisao.py`; `src/tratamento_erros.py`; `src/recuperacao.py` |
| Apresentação do resultado | `src/formatacao.py` e `apresentar_relatorio` em `src/main.py` |
| Persistência e retomada | `src/checkpoint.py` |
| Registros de execução | `src/registro.py` |

## Registros de execução

Cada execução acrescenta eventos ao arquivo `logs/execucao.log`, que fica fora do Git. Exemplo:

```text
2026-12-06 19:31:08,665 INFO inicio sessao=- aplicacao=1.1.0 prompts=2026-12-06 modelo=gemini-3.5-flash-lite max_tokens=4096 temperatura=None timeout_segundos=60
2026-12-06 19:31:08,681 INFO resposta_registrada sessao=9a89577e tipo=principal principais=1 esclarecimentos=0
2026-12-06 19:31:09,851 INFO analise_concluida sessao=9a89577e decisao=continuar
2026-12-06 19:31:10,483 INFO pergunta_gerada sessao=9a89577e tipo=principal
2026-12-06 19:31:11,430 INFO entrevista_finalizada sessao=9a89577e status=concluida principais=2 esclarecimentos=0
2026-12-06 19:31:13,106 INFO relatorio_apresentado sessao=9a89577e oportunidades=2
```

Os registros guardam o tipo do evento, contadores, a decisão tomada, as categorias detectadas pela triagem e, nas falhas, a etapa, o tipo do erro e o código de resposta. Eles não guardam a chave, as perguntas, as respostas nem o conteúdo do relatório.

## Confidencialidade

- A triagem local recusa respostas com e-mail, telefone, CPF com pontuação, endereço de site, credencial rotulada ou valor em reais. A resposta recusada não é registrada, salva nem enviada ao modelo.
- Um checkpoint antigo com esses padrões não é reutilizado sem confirmação.
- O relatório passa pela mesma triagem antes de ser exibido.
- A triagem não reconhece nomes de pessoas, clientes ou sistemas, CPF sem pontuação nem segredos sem rótulo. Por isso o relatório termina com um checklist que deve ser conferido por quem o gerou.
- A pasta `checkpoints/` fica fora do Git.

## Evidências

O arquivo [RELATORIO_EXECUCAO.md](RELATORIO_EXECUCAO.md) registra os cenários executados, os resultados observados e a validação em ambiente limpo.

Marcos do projeto:

| Marco | O que demonstra |
|---|---|
| `p0-basico` | Entrevista no terminal com perguntas geradas pelo Gemini, chave fora do código e dependências declaradas |
| `p0-intermediario` | Responsabilidades separadas, erros tratados com mensagens compreensíveis e documentação de instalação, configuração e testes |
| `p0-avancado` | Parâmetros ajustáveis pelo ambiente, registros de execução, versões documentadas, testes sem chamada real e validação em ambiente limpo |

## Limites do projeto

- É uma aplicação de terminal para uma pessoa por vez. Não há interface web, banco de dados nem contas de usuário.
- O relatório aponta oportunidades para discussão. Ele não avalia custo, viabilidade técnica ou retorno.
- A entrevista é curta por decisão de projeto: até 6 perguntas principais e 4 esclarecimentos.
- Só o Gemini é suportado.

## Limitações conhecidas

- A triagem trata como telefone qualquer número de oito dígitos e intervalos como "2024-2025", e pede reformulação.
- Os esclarecimentos só são usados depois das 6 perguntas principais.
- O conteúdo das perguntas e do relatório depende do modelo e pode variar entre execuções.
- A cota gratuita da API pode ser atingida depois de várias execuções seguidas.
- O relatório é exibido apenas no terminal.
