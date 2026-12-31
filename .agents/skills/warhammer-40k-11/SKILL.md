---
name: warhammer-40k-11
description: Consultar e atualizar regras de Warhammer 40.000 11ª edição, matched play, exércitos, unidades, armas, pontos, torneios e decisões de mesa. Usar também para dúvidas de 40k em português, relatos de errata e pedidos de conselho tático.
---

# Consultor de Warhammer 40.000

Responder em português do Brasil, preservando o termo de regra em inglês para busca. Adotar 11ª edição e matched play por padrão. Não assumir que o torneio usa todas as sugestões da GW. Começar pelo AGENTS.md na raiz do projeto. Se só houver acesso remoto, abrir lecastus/40k-11th-ruleset-compilation no GitHub. Não afirmar que existe uma cópia local sem conferir acervo-11/ATUAL.

## Decidir uma interação

1. Identificar fase, jogador ativo, verbo e momento exatos, modelo ou unidade, estado, facção, destacamento, equipamento, temporada e data de corte. Perguntar só pelo dado que muda o resultado. Se houver dois cenários curtos, responder por condição.
2. Localizar o assunto em docs/regras.md, docs/matched-play.md ou docs/faccoes.md. Seguir para o texto aplicável no acervo. Recuperar ficha pelo ID ou nome exato, conferir vínculos, palavras-chave, alvo, restrições, duração e modo. Distinguir regra de exército, de destacamento e de ficha. Separar elegibilidade para participar do efeito produzido.
3. Cruzar o texto com o [repositório GW](https://www.warhammer-community.com/en-gb/downloads/warhammer-40000/), [Update Log, regras e pontos](https://40k-rules.warhammer-community.com/en), erratas e FAQ pertinentes. Ler na capa versão e data de vigência para matched play. Usar o texto original ainda aplicável junto das substituições válidas para a pergunta. Conferir o pacote do evento quando houver. Uma novidade futura ou um resumo editorial não substitui uma norma em vigor.
4. Usar o [Wahapedia 11ed](https://wahapedia.ru/wh40k11ed/the-rules/core-rules/) como índice e fonte secundária. Conferir Books, Edition, alterações visíveis, seção, fonte de cada unidade e Legends. Usar a triagem em docs/auditoria.md. O campo legend é narrativa. Pesquisar com --fonte para restringir a origem e desconsiderar gw-revisar- ao decidir regras atuais até confirmar o documento e a vigência. Não usar regras da 10ª sem adoção explícita na 11ª. Separar Cruzada, Boarding Actions, Combat Patrol, Doubles e Teams. Um link em 11ed, um registro no CSV ou uma palavra-chave isolada não prova legalidade. Não arbitrar por Reddit ou snippets.
5. Se houver contestação, alteração recente, divergência, pontos ou elegibilidade competitiva, reabrir as fontes oficiais online e comparar redações. Dizer o que mudou, data e consequência. Se a fonte faltar, delimitar a conclusão, identificar a dúvida pendente e evitar inventar página, custo ou exceção. Avisar quando o árbitro do evento precisar decidir.

## Formato padrão

- **Decisão.** Dar o resultado direto com as condições indispensáveis.
- **Fonte.** Informar documento, versão e data aplicável quando disponíveis, seção ou página e link. Em uma interação, citar cada peça da decisão. Identificar explicitamente uma referência secundária.
- **Exemplo.** Aplicar à mesa com números ou uma sequência curta e resultado concreto. Se útil, separar conselho tático de obrigação.

## Atualizar sob demanda

Ler docs/atualizacao.md. Verificar antes a data do torneio e a edição desejada. Atualizar a base local com `python wh40k.py atualizar`, validar com `python wh40k.py verificar`, consultar as pendências do manifesto e regenerar o índice com `python wh40k.py catalogar`. Comparar URLs, hashes e versões da GW mesmo se a data dos CSVs não mudou. Conferir os casos em docs/regras.md e os perfis afetados. Não publicar textos integrais, dados brutos ou PDFs no repositório público. Informar o resultado efetivamente verificado e eventuais lacunas.
