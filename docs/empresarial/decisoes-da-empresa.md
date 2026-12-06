# Decisões que dependem da empresa

Estes pontos não podem ser resolvidos só no código. Cada um precisa de uma decisão registrada antes do uso com dados reais.

| Tema | Pergunta a responder | Situação atual |
|---|---|---|
| Fornecedor de IA | A empresa autoriza enviar as respostas a este serviço? Em qual plano e contrato? | Chave pessoal em plano gratuito, usada só com dados fictícios |
| Tratamento de dados | Quem é o responsável pelos dados das entrevistas e qual é a base legal (LGPD)? | Não definido |
| Aviso ao participante | Que texto de consentimento a pessoa lê antes de responder? | Há apenas o aviso de confidencialidade na tela |
| Retenção | Por quanto tempo relatórios e registros são guardados e onde? | Ficam no computador até serem apagados |
| Integração com a plataforma | Como a plataforma recebe o relatório: arquivo, API, banco de dados? | Arquivo JSON documentado em [exportacao.md](exportacao.md) |
| Uso em palestras | Vários participantes respondem ao mesmo tempo? Pelo celular ou navegador? | Terminal, uma pessoa por vez |
| Identificação | O relatório deve ser ligado ao participante? Como? | Apenas um código de sessão ao acaso |
| Acesso | Quem pode ver os relatórios exportados? | Quem tem acesso à pasta de dados |
| Custo e cota | Qual é o limite de gasto e o volume esperado por evento? | Não medido em escala |
| Revisão | Quem aprova o relatório: o participante, o palestrante ou os dois? | Quem responde aprova |
| Suporte | Quem atende falhas durante um evento? | Não definido |

## Caminho sugerido para a integração

1. Piloto com um grupo pequeno, no terminal, com dados fictícios ou genéricos, para avaliar a qualidade dos relatórios.
2. Definir fornecedor, contrato e aviso ao participante.
3. Expor o mesmo núcleo (perguntas, análise, relatório) como um serviço chamado pela plataforma, mantendo os limites, a triagem e a aprovação.
4. Fazer a plataforma consumir o JSON no formato já documentado.
