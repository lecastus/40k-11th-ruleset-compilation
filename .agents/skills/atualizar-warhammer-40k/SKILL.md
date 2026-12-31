---
name: atualizar-warhammer-40k
description: Atualizar o acervo de Warhammer 40.000 11ª edição quando houver uma mudança de regras, nova errata, atualização de pontos, temporada ou pedido de ressincronizar o Wahapedia. Usar para comparar revisões e verificar a cobertura da base.
---

# Atualizar o consultor de 40k

1. Ler AGENTS.md e docs/atualizacao.md na raiz. Conferir a edição solicitada, data de corte e último manifesto. Não inferir que a última captura é a última vigência. Preservar toda pasta de captura anterior.
2. Verificar [downloads GW](https://www.warhammer-community.com/en-gb/downloads/warhammer-40000/) e [Update Log](https://40k-rules.warhammer-community.com/en). Comparar Core, Universal Rules, FAQs, MFM, packs e Event Companion. Abrir os novos PDFs e checar capa, idioma, data para matched play e trechos alterados. Atualizar fontes.json somente para origens validadas. Revisar o pacote de missões se a temporada mudou.
3. Em terminal na raiz, executar `python -m unittest discover -v`, depois `python wh40k.py atualizar` e `python wh40k.py verificar`. O programa descobre o XLSX em [Data Export](https://wahapedia.ru/wh40k11ed/the-rules/data-export/). Não completar CSV ausente com outra edição. Se o sistema local estiver inacessível, usar o workflow autorizado no repositório do projeto. Deixar claro que a execução remota só renova o índice público.
4. Conferir no manifesto as diferenças de arquivos, hashes, pendências, contagens, novas tabelas e edições. Examinar o motivo de desaparecimentos ou queda relevante antes de aceitar redução. Não promover um documento pela simples presença em revisar-. Comparar a data do exportador com a data de publicação da GW, registrando atrasos.
5. Executar `python wh40k.py ficha "Hearthkyn Warriors"`, `python wh40k.py faccao NEC` e `python wh40k.py buscar "Reanimation Protocols" --fonte necron`. Conferir também uma unidade diretamente afetada pela nova revisão. Comparar texto, pontos, vínculo e permissões contra a fonte GW. Repetir os exemplos de docs/regras.md pertinentes e atualizar as conclusões afetadas.
6. Regenerar a navegação com `python wh40k.py catalogar`. Conferir se todos os grupos de Factions estão representados e se links de amostra apontam para 11ed. Verificar se algum capítulo ou modo novo precisa de tratamento separado. Atualizar o guia de facções e as páginas de regras pertinentes. Segregar decisões históricas por data.
7. Publicar no repositório autorizado apenas guias e metadados do índice. Não enviar os PDFs, CSVs, HTML, textos extraídos, banco ou resultados completos das consultas. Registrar o que mudou, a data de vigência, o que foi testado e quais fontes ficaram sem confirmação. Não afirmar que o computador foi sincronizado se apenas o workflow remoto rodou.
