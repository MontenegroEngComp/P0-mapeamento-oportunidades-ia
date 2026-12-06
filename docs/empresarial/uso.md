# Como usar

## Antes de começar

- Não informe nomes de pessoas, clientes ou fornecedores, valores, senhas, e-mails, telefones ou documentos.
- Descreva a rotina de forma genérica: "consolido pedidos da equipe em uma planilha", e não o conteúdo dos pedidos.
- As respostas são enviadas a um serviço externo de IA para serem interpretadas.

## Iniciar

```text
python src/main.py
```

A aplicação faz até 6 perguntas principais e até 4 pedidos de esclarecimento. Responda em texto livre e pressione Enter.

## Comandos durante a entrevista

| Comando | O que faz |
|---|---|
| `ajuda` | Mostra a lista de comandos |
| `corrigir` | Descarta a resposta anterior para você refazê-la |
| `pular` | Registra que você não sabe informar e segue adiante |
| `gerar relatório` | Pede o relatório com o que já foi coletado |
| Ctrl + C | Interrompe; o progresso fica salvo |

Ao abrir de novo, a aplicação pergunta se você quer continuar de onde parou.

## Quando uma resposta é recusada

Se a resposta parecer conter e-mail, telefone, CPF, endereço de site, credencial, valor em reais ou uma ordem dirigida à IA, ela não é registrada nem enviada. Reescreva sem esse dado.

## Relatório

Cada oportunidade traz: escopo, área, processo atual, problema, tipo de tarefa, tipo de IA sugerido com a justificativa, o que foi relatado que sustenta a proposta, benefício esperado, primeiro passo, informações que faltaram, dependências, riscos e hipóteses a confirmar.

Depois de ler, a aplicação pergunta:

```text
Você aprova este relatório para exportação? (s/n):
```

- `s`: grava dois arquivos na pasta `relatorios`, um para leitura (`.md`) e um para integração (`.json`).
- `n`: você pode pedir uma nova versão (até 3). Se nenhuma for aprovada, nada é exportado.

Antes de compartilhar o relatório, confira o checklist de confidencialidade no final dele.
