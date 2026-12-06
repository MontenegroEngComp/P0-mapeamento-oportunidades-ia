# Relatório de execução — P0

Projeto: Mapeamento Inteligente de Oportunidades de IA
Repositório: https://github.com/MontenegroEngComp/P0-mapeamento-oportunidades-ia
Verificações feitas em 06/12/2026, no Windows 11 Pro, com Python 3.12.10, `google-genai` 3.7.0 e `python-dotenv` 1.2.4. Todos os dados usados são fictícios.

## Evolução por nível

**Básico (`p0-basico`).** Entrevista no terminal: o programa lê a resposta, envia o histórico ao Gemini e mostra a pergunta seguinte gerada pelo modelo. A chave fica no `.env`, fora do Git, e as dependências estão em `requirements.txt`.

**Intermediário (`p0-intermediario`).** O código foi separado em módulos (configuração, análise, decisão, relatório, formatação, erros, nova tentativa, checkpoint, privacidade). O modelo passou a devolver um JSON que o Python valida antes de decidir o próximo passo. Entraram o relatório final, as mensagens para cada erro previsto, a retomada por checkpoint, a triagem de dados sensíveis e o README com instalação, configuração e testes.

**Avançado (`p0-avancado`).** Modelo, limite de tokens, temperatura e tempo limite passaram a ser ajustados por variáveis de ambiente. A aplicação grava registros de execução sem chaves nem conteúdo das respostas. As versões das dependências foram fixadas, os testes simulam o fluxo inteiro sem chamar o modelo e a instalação foi validada em ambiente limpo.

## Decisões principais

| Decisão tomada | Alternativa considerada | Justificativa |
|---|---|---|
| O Python controla o fluxo e os limites; o modelo só interpreta as respostas e devolve um JSON validado | Deixar o modelo decidir quando encerrar a entrevista | Os limites de 6 perguntas principais e 4 esclarecimentos ficam garantidos e a decisão pode ser testada sem o modelo |
| Salvar um checkpoint a cada passo, com a fase da entrevista | Salvar só ao final | Uma falha da API ou uma interrupção não perde respostas, e a retomada não repete pergunta nem altera os contadores |
| Triar dados sensíveis no Python antes de registrar, salvar ou enviar a resposta | Apenas instruir o modelo a não pedir nem repetir dados sensíveis | A instrução só age depois que o texto já saiu do computador |
| Configurar chave e parâmetros por variáveis de ambiente | Constantes no código | A chave nunca entra no repositório e o comportamento muda sem editar a lógica |
| Testar com scripts que substituem o cliente do Gemini por respostas simuladas | Testar só com chamadas reais | Os erros previstos podem ser reproduzidos sob controle, sem chave e sem gastar a cota |

## Testes e resultados

Tipos: **real** chama o Gemini; **simulado** substitui o cliente por respostas preparadas (`python src/teste_fluxo_simulado.py`); **local** não depende do modelo.

| Teste | Entrada ou situação | Resultado esperado | Resultado obtido |
|---|---|---|---|
| Entrada válida (real) | "Toda semana consolido manualmente os pedidos fictícios da equipe em uma planilha..." | Pergunta de continuação e relatório coerentes | Segunda pergunta sobre o departamento; relatório com duas oportunidades |
| Entrada vazia (simulado) | Texto vazio e só espaços | Orientação, sem envio ao modelo | "A resposta não pode estar vazia. Tente novamente."; nenhuma chamada |
| Credencial ausente (real) | Clone novo, sem `.env` | Aviso sem expor dados | "A chave de acesso não foi configurada. Copie .env.example para .env e preencha GEMINI_API_KEY." |
| Credencial inválida (real) | Chave fictícia definida só no processo de teste | Encerramento controlado | "Falha de autenticação. Verifique a API key."; resposta preservada no checkpoint |
| Configuração inválida (simulado) | `GEMINI_MAX_TOKENS=muitos` | Mensagem citando a variável | "GEMINI_MAX_TOKENS deve ser um número inteiro maior que zero." |
| Modelo inexistente (real) | `GEMINI_MODELO=modelo-inexistente` | Mensagem compreensível | "O modelo solicitado não foi encontrado. Verifique GEMINI_MODELO." |
| Serviço indisponível (simulado) | Erro 503 em duas tentativas | Nova tentativa e mensagem | Uma nova tentativa; "O serviço de IA está indisponível. Tente novamente mais tarde." |
| Falha de comunicação (simulado) | `ConnectionError` | Mensagem compreensível | "Falha ou demora na conexão com o serviço." |
| Timeout (simulado) | `TimeoutError` | Mensagem compreensível | "Falha ou demora na conexão com o serviço." |
| Resposta vazia ou inesperada (simulado) | Texto vazio; texto que não é JSON; JSON incompleto | Falha explicada, sem relatório | "O serviço de IA devolveu uma resposta vazia ou em formato inesperado." |
| Parâmetros pelo ambiente (simulado) | `GEMINI_MAX_TOKENS=512`, `GEMINI_TEMPERATURA=0.7` | Valores chegam à solicitação | Valores presentes em todas as solicitações |
| Configuração (local) | `python src/teste_configuracao.py` | Padrões, ajustes e recusas corretos | Todos os casos passaram |
| Triagem de dados (local) | `python src/teste_privacidade.py` | E-mail, telefone, CPF, site, credencial e valor detectados | Oito exemplos com o resultado esperado |
| Resposta recusada (simulado) | Resposta com e-mail fictício, depois reformulada | Só a reformulação é registrada | O e-mail não chegou ao modelo, ao checkpoint nem aos registros |
| Registros (simulado e real) | `logs/execucao.log` após as execuções | Eventos sem chave nem conteúdo | Só eventos, contadores e decisões |
| Retomada (real) | Interromper na segunda pergunta e executar de novo | Mesma pergunta, sem duplicar resposta | Pergunta reapareceu; entrevista terminou com 2 perguntas principais |
| Retomada do relatório (simulado) | Interrupção durante a geração | Recomeça no relatório | Relatório gerado sem novas perguntas; checkpoint apagado ao concluir |
| Ambiente limpo (real) | Clone novo, ambiente virtual novo, passos do README | Instalar, testar e executar sem ajuda | Concluído após uma correção no README (ver abaixo) |
| Proteção de segredo (inspeção) | Arquivos rastreados e histórico do Git | Nenhuma credencial real | Só `.env.example` sem valor; nenhuma chave no histórico |

Os onze scripts locais e simulados listados no README passaram sem chave e sem internet. Os cenários simulados de interrupção durante a análise e durante o relatório foram executados com um roteiro auxiliar que não está no repositório.

## Falhas e limitações

**Teste classificado errado no README.** Na validação em ambiente limpo, `python src/teste_formatacao.py` falhou com "Chave GEMINI_API_KEY não encontrada". O README o listava entre os testes locais, mas ele chama o Gemini. Foi identificado ao rodar os testes no clone sem `.env`. O README foi corrigido e os testes foram repetidos no clone.

**Modelo indisponível.** O modelo indicado no roteiro inicial devolveu erro 404 para contas novas. Foi identificado na primeira chamada real e trocado por `gemini-3.5-flash-lite`, que hoje é configurável.

**Cota da API.** Depois de várias execuções reais seguidas a API devolveu erro 429. Isso motivou os testes simulados e a mensagem específica para limite de uso. A limitação permanece: é da cota gratuita.

**Análise otimista do modelo.** O modelo marcava o nível do departamento como investigado só porque a pergunta havia sido feita. Foi identificado nos testes de análise. O Python passou a calcular esse campo a partir da situação informada.

**Limitações que permanecem.** A triagem não reconhece nomes de pessoas, clientes ou sistemas, CPF sem pontuação nem segredos sem rótulo; por isso o relatório termina com um checklist manual. Números de oito dígitos e intervalos de anos são tratados como telefone. O relatório é exibido só no terminal. O texto das perguntas e do relatório varia entre execuções.

## Uso de IA no desenvolvimento

Sou a autora e a responsável pelo projeto: escolhi o problema, conduzi as etapas, decidi o que entrava e aprovei cada mudança. Usei duas ferramentas de IA como apoio.

| Ferramenta | Tarefa delegada | Resultado aproveitado | Correções ou alterações | Forma de verificação |
|---|---|---|---|---|
| ChatGPT | Dividir o trabalho em etapas, explicar cada uma e propor o código inicial de cada etapa | Estrutura da entrevista, análise em JSON, decisão, relatório, checkpoint e detector de dados sensíveis | Troca do modelo indisponível; ajuste das regras de suficiência; remoção de comentários; adaptação aos nomes já usados no projeto | Execução de cada etapa no terminal antes de seguir para a próxima |
| Claude Code (no VS Code) | Aplicar as etapas no repositório, corrigir bugs, propor e implementar melhorias, escrever testes simulados, os módulos de configuração e de registros e a primeira versão da documentação | Correções da retomada e da cobertura por nível, triagem integrada ao fluxo, testes do fluxo simulado, README e este relatório | As mudanças foram revisadas e aprovadas por etapa; trechos equivalentes aos já existentes foram descartados | Testes locais e simulados, execuções reais com dados fictícios e validação em ambiente limpo |

A narração do vídeo de demonstração foi gerada por síntese de voz a partir de um roteiro.

## Reflexão final

**Principal aprendizado.** Um modelo de linguagem funciona melhor quando recebe uma tarefa estreita. Deixar o Python com os limites, a decisão e a validação tornou o comportamento previsível e testável.

**Competência mais desenvolvida.** Tratar falhas de uma integração externa: classificar erros, repetir só o que é temporário e preservar o estado para retomar.

**Aspecto a aprimorar.** A proteção de dados ainda depende de padrões fixos e de revisão manual. Também quero organizar os testes em um executor único, em vez de scripts separados.
