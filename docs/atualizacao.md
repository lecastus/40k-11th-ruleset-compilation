# Atualizar e verificar o acervo

O programa usa **Python 3.10 ou superior** e a biblioteca padrão, incluindo SQLite. Opcionalmente inclua o executável `pdftotext` do Poppler no PATH antes da coleta. Ele permite busca no texto dos PDFs. Sem ele os PDFs continuam disponíveis para leitura e as buscas cobrem a exportação e o texto das páginas.

## Atualização local

Execute na raiz de uma cópia do projeto. Se já houver um trabalho anterior, preserve-o e confira quais arquivos coincidem antes de integrar. O programa escreve em `acervo-11/`. O comando de catálogo também atualiza os guias gerados de `indice/`.

```powershell
python -m unittest discover -v
python wh40k.py atualizar
python wh40k.py verificar
python wh40k.py ficha "Hearthkyn Warriors"
python wh40k.py faccao LoV
python wh40k.py buscar "Reanimation Protocols" --fonte necron --limite 6
python wh40k.py catalogar
```

Depois da primeira captura, `ficha`, `faccao`, `buscar`, `verificar` e `reindexar` funcionam offline. Prefira os termos originais em inglês. Os PDFs adicionais ainda sem classificação ficam fora da busca padrão. Para examinar esse histórico, inclua explicitamente `--fonte revisar`. Para homônimos ou variantes, consulte a sigla da facção e repita `ficha` com o ID, preservando zeros iniciais.

## O que o programa confere

1. Abre [Data Export](https://wahapedia.ru/wh40k11ed/the-rules/data-export/) e resolve o hiperlink da planilha. Examina relacionamentos internos do XLSX sem executar macros. Deduplica os links repetidos nas duas línguas e exige as tabelas conhecidas. Nomes novos válidos entram na coleta. Endereços de outra edição interrompem a operação.
2. Lê `Last_update.csv` antes e depois dos downloads. Se houver mudança, a captura não é promovida. Cada tabela preserva dados originais. O leitor aceita BOM, campos vazios, aspas de polegadas e descrições em mais de uma linha. Uma tabela sem registros, como Detachments_chapter_dp na primeira coleta, pode ser legítima.
3. Coleta páginas de regra, missões e facções. Baixa PDFs conhecidos e PDFs em inglês de famílias relevantes encontrados nas páginas. Os que ainda não foram identificados ficam com prefixo `revisar-`. Uma versão antiga pode aparecer porque a GW ou a compilação preserva históricos. **O nome, a data do download e o sucesso técnico não definem a vigência.**
4. Monta o SQLite, compara contagens e integridade e grava o manifesto. Cada captura ganha sua própria pasta em UTC. Só depois das verificações o programa troca o pequeno arquivo `ATUAL`. Compare `alterados`, `ausentes`, `quedas` e `pendencias`. Na primeira execução, uma pendência de documento complementar é registrada sem bloquear o uso dos CSVs. Nas demais, a perda de um arquivo antes presente ou uma redução superior a 20% em uma tabela preserva o ponteiro anterior.
5. Uma redução legítima pode ser aceita depois da conferência com `python wh40k.py atualizar --aceitar-reducao`. A opção não desliga a validação de edição, esquema e integridade. Se apenas o banco precisar ser recriado, use `python wh40k.py reindexar` e confirme com `verificar`. As pastas antigas ficam preservadas. Não some tabelas de capturas diferentes.

## Consulta e rastreio

| Pergunta | Tabelas ou arquivo | Chave e cuidado |
|---|---|---|
| Qual ficha é esta? | Factions, Datasheets, Source | Cruze faction_id e source_id com id das respectivas tabelas. Confira edition, name e type da obra, virtual e a versão da errata. O campo legend traz narrativa, sem relação com o status Legends. |
| Qual o perfil? | Datasheets_models, Datasheets_keywords, Datasheets_unit_composition | datasheet_id. Confira modelo específico, tamanho e palavra-chave de facção. |
| Quanto custa e quais armas leva? | Datasheets_models_cost, Datasheets_options, Datasheets_wargear | datasheet_id e line. Confira custo do tamanho escolhido, equipamento alternativo e pontos atuais na GW. |
| Quais habilidades valem? | Datasheets_abilities, Abilities | Ligue ability_id a id quando existir. Muitas habilidades têm texto específico na própria linha. |
| Quem pode acompanhar? | Datasheets_leader e Datasheets | Consulte leader_id e attached_id nos dois sentidos. Confirme Support e limitações em §19 e na ficha. |
| Quais destacamentos e DP? | Detachments, Detachments_chapter_dp, Detachment_abilities, Datasheets_detachment_abilities | Cruze detachment_id e detachment_ability_id. Confira type, capítulo e Force Disposition. |
| Posso usar um estratagema? | Datasheets_stratagems, Stratagems | Ligue stratagem_id a id. Confirme a fase, custo, alvo, destacamento e regra universal atualizada. |
| E uma melhoria? | Datasheets_enhancements, Enhancements, Enhancements_wargear | enhancement_id e detachment_id. Confira o portador, Upgrade, custo e unidade anexada. |
| Qual a atualização? | Last_update e manifesto.json | Data da exportação, hashes e links. A vigência da GW é apurada em separado. |
| Onde está o texto? | trechos e registros | Busca normalizada. Nos PDFs o número após @ é a página física, nos HTML é a linha de texto e nos CSVs o registro lógico. Reabra a fonte antes de citar. |

### Conferência editorial obrigatória para alegar atualidade

- Abrir [Warhammer Community](https://www.warhammer-community.com/en-gb/downloads/warhammer-40000/) e [Rules, Updates and Points](https://40k-rules.warhammer-community.com/en). Verificar Update Log, FAQs, regras universais, Munitorum Field Manual, Faction Packs e Companion vigente. A captura HTML não executa JavaScript. Um portal dinâmico pode exigir leitura direta.
- Registrar separadamente data da publicação, data de entrada em vigor e corte do torneio. Para dúvidas antigas, utilizar a revisão da data pedida. Conferir a capa antes de confiar no rótulo Books. Um PDF de revisão pode corrigir parte de um Codex sem conter todas as regras.
- Conferir se a temporada mudou. Se mudou, rever `fontes.json`, os perfis e o guia de missões. Uma URL nova em `revisar-` é uma pista. Antes de promover um documento, identificar modo, idioma, edição, escopo e substituições. Conservar referências antigas somente quando identificadas como históricas.
- Repetir os exemplos de carga, Deep Strike, cobertura, dano, choque e reanimação. Conferir pelo menos uma unidade, uma interação com estratagema e uma regra de pontuação afetadas. Atualizar os guias que mudaram. Não atribuir a uma revisão uma alteração não demonstrada pela fonte.

## Atualização do repositório público

Em [Actions → Verificar o catálogo de 40k](https://github.com/lecastus/40k-11th-ruleset-compilation/actions/workflows/verificar.yml), use **Run workflow** na main. O fluxo também valida mudanças no importador, testes, fontes e no próprio workflow. Não há rotina periódica. A execução usa ambiente temporário e publica somente o índice de fichas e metadados de proveniência. Isso não sincroniza computadores. Para renovar a cópia pessoal, execute a atualização nela.

Cada execução do serviço começa em ambiente limpo. A comparação automática com captura anterior vale para atualizações locais com ATUAL. Compare o histórico de `indice/fontes.json` ao revisar uma atualização remota. Não publique os arquivos integrais em commits, artefatos públicos ou saídas dos testes.
