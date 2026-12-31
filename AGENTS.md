# Consultor de Warhammer 40.000 · 11ª edição

**Objetivo permanente deste projeto.** Responder dúvidas de regra em português com decisão precisa, fonte identificável e exemplo de mesa. Priorizar matched play. Quando a pergunta for estratégica, explicar separadamente o que a regra permite e por que uma escolha pode funcionar. Não completar lacunas com hábitos da 10ª edição.

Leia a [skill do projeto](.agents/skills/warhammer-40k-11/SKILL.md). Antes de afirmar atualidade, conferir a data de vigência da fonte oficial. Se o usuário contestar, reabrir a fonte, a errata e a FAQ pertinentes. Corrigir conclusões anteriores quando a evidência mudar.

## Mapa

| Procurar | Abrir | Como usar |
|---|---|---|
| Resposta, fontes e desempate | [.agents/skills/warhammer-40k-11/SKILL.md](.agents/skills/warhammer-40k-11/SKILL.md) | Siga a ordem de consulta e o formato decisão, fonte e exemplo. |
| Mecânica geral | [docs/regras.md](docs/regras.md) | §§01–06 conceitos e ataques, 07–12 turno, 13–16 terreno e táticas, 17–23 regras avançadas, 24 habilidades e 25 listas. |
| Missão e torneio | [docs/matched-play.md](docs/matched-play.md) | Diferencie Mission Deck 2026–27 de Event Companion. Confira layouts, janelas de pontuação, ações e CP. |
| Regras de exército | [docs/faccoes.md](docs/faccoes.md) | 24 perfis, 11 capítulos, indicação de unidades e categoria Unbound Adversaries. |
| Unidade ou capítulo | [indice/README.md](indice/README.md) | Abra o arquivo da sigla, por exemplo [LoV](indice/LoV.md). Consulte ID, nome, obra, edição de origem, indicador virtual e link. O campo legend do CSV é narrativo. Confira Legends na fonte e no regulamento. |
| Edição e Legends | [docs/auditoria.md](docs/auditoria.md) | Separe a edição da obra, a edição da página, Legends e os casos sem fonte. Não use resultados de gw-revisar- como regra vigente sem confirmar. |
| Fontes iniciais | [fontes.json](fontes.json) | Endereços GW, exportação, páginas de facção e PDFs conhecidos. É uma lista de partida. |
| O que foi efetivamente coletado | [indice/fontes.json](indice/fontes.json) | URLs e hashes, quantidade por tabela e falhas da execução. Data da coleta difere de publicação e vigência. |
| Importar e auditar | [docs/atualizacao.md](docs/atualizacao.md) | Rotina, verificações e recuperação. Atalho para Windows em [Atualizar-40k.cmd](Atualizar-40k.cmd). Implementação em [wh40k.py](wh40k.py), testes em [test_wh40k.py](test_wh40k.py) e [workflow](.github/workflows/verificar.yml). |

## Acervo pessoal

Resolva `acervo-11/ATUAL` primeiro. Ele contém o nome da pasta da captura válida. Se não existir, só há índice e guias disponíveis. Não invente acesso ao texto completo. Baixe-o pelo atualizador quando houver um terminal ou consulte online a fonte de cada entrada.

| Dentro da captura | Conteúdo |
|---|---|
| `manifesto.json` | Provedores, hashes SHA-256, falhas, diferenças e contagens. |
| `wah/` | Página de exportação e planilha de especificação da 11ª. |
| `csv/` | Todos os CSVs anunciados, preservados byte a byte. |
| `html/` | Páginas das facções, Core, apêndice, temporada, torneios e portais. |
| `pdf/` | Documentos GW coletados. Os nomes iniciados por `revisar-` exigem identificação. |
| `texto/` | Texto de HTML e, havendo pdftotext, PDFs por página. Consulte o original para diagramas, alterações marcadas e tabelas. |
| `consulta.sqlite` | Tabelas de origem, registros e trechos. Reconstruível com `reindexar`. |

## Roteiro rápido

```powershell
python wh40k.py verificar
python wh40k.py ficha "Hearthkyn Warriors"
python wh40k.py faccao LoV
python wh40k.py buscar "Reanimation Protocols" --fonte necron
python wh40k.py buscar "11.04" --fonte core
```

Os CSVs e a compilação são fontes auxiliares. Cruzar sempre [downloads da GW](https://www.warhammer-community.com/en-gb/downloads/warhammer-40000/), [regras e pontos](https://40k-rules.warhammer-community.com/en) e a norma específica aplicável à data. Filtrar publicações históricas, Legends, regras de outros modos e fichas virtuais. Não tratar a presença de um item na base como aprovação automática de torneio.

## Manutenção

Nunca apagar a base anterior por causa de uma falha. Não alterar arquivos do usuário de tentativas anteriores sem inventariá-los. Não colocar o diretório de captura, o banco ou os textos integrais em commits públicos. Ao receber pedido de atualização, seguir a [skill de atualização](.agents/skills/atualizar-warhammer-40k/SKILL.md) e informar as alterações verificadas, as consultas testadas e as fontes ainda pendentes.
