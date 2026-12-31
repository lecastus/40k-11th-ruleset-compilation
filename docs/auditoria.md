# Auditoria da exportação de 30/12/2026

**1.488 fichas não significam 1.488 opções de torneio.** Na captura de 31/12, todos os links usam o caminho da 11ª edição. A obra de origem separa 357 fichas rotuladas como Legends e outras 39 que pedem verificação de edição ou origem. As 1.092 restantes passam apenas pelo filtro inicial. Cada escolha continua dependendo da atualização da GW e das regras do evento.

Fonte de contagem · [Índice desta captura](https://github.com/lecastus/40k-11th-ruleset-compilation/tree/e7890cd558ceae6162dbda94129d4887539762bf/indice) e [exportação](https://wahapedia.ru/wh40k11ed/the-rules/data-export/). Esta página é um retrato datado. Para a edição mais recente do catálogo, abra o [índice atual](../indice/README.md).

## Como classificar

1. Ligue `Datasheets.source_id` a `Source.id`. A coluna `legend` dos CSVs contém texto narrativo. Ela não informa se a unidade pertence a Warhammer Legends.
2. Separe as obras cujo nome contém Legends, inclusive as que também trazem edição 11. Das 357 neste grupo, 352 trazem edição 11 e cinco, edição 0.
3. Entre os demais registros, 36 têm obra Forge World com edição 0, um tem edição 10 e dois não têm correspondência identificada na tabela de fontes. Confira-os individualmente. O valor 0 não define uma edição válida.
4. Para as 1.092 referências à 11ª restantes, confirme o perfil atual, marca de ficha virtual, regras da facção, restrições no destacamento, aliados, pontos e pacote do organizador. Não deduza que a lista é legal apenas pelo resultado desse filtro.

| Grupo | Total | Obra Legends | Outra origem a conferir | 11ª sem rótulo Legends |
|---|---:|---:|---:|---:|
| [Adepta Sororitas](../indice/AS.md) | 38 | 5 | 0 | 33 |
| [Adeptus Custodes](../indice/AC.md) | 36 | 7 | 2 | 27 |
| [Adeptus Mechanicus](../indice/AdM.md) | 38 | 4 | 0 | 34 |
| [Adeptus Titanicus](../indice/TL.md) | 4 | 0 | 0 | 4 |
| [Aeldari](../indice/AE.md) | 99 | 23 | 2 | 74 |
| [Astra Militarum](../indice/AM.md) | 135 | 63 | 3 | 69 |
| [Chaos Daemons](../indice/CD.md) | 101 | 27 | 0 | 74 |
| [Chaos Knights](../indice/QT.md) | 37 | 10 | 9 | 18 |
| [Chaos Space Marines](../indice/CSM.md) | 89 | 31 | 0 | 58 |
| [Death Guard](../indice/DG.md) | 49 | 13 | 0 | 36 |
| [Drukhari](../indice/DRU.md) | 46 | 9 | 0 | 37 |
| [Emperor’s Children](../indice/EC.md) | 23 | 0 | 0 | 23 |
| [Genestealer Cults](../indice/GC.md) | 146 | 56 | 1 | 89 |
| [Grey Knights](../indice/GK.md) | 31 | 5 | 1 | 25 |
| [Imperial Agents](../indice/AoI.md) | 46 | 17 | 0 | 29 |
| [Imperial Knights](../indice/QI.md) | 28 | 0 | 10 | 18 |
| [Leagues of Votann](../indice/LoV.md) | 22 | 0 | 0 | 22 |
| [Necrons](../indice/NEC.md) | 64 | 12 | 1 | 51 |
| [Orks](../indice/ORK.md) | 68 | 12 | 1 | 55 |
| [Space Marines](../indice/SM.md) | 195 | 29 | 3 | 163 |
| [Thousand Sons](../indice/TS.md) | 38 | 4 | 0 | 34 |
| [Tyranids](../indice/TYR.md) | 57 | 5 | 2 | 50 |
| [T’au Empire](../indice/TAU.md) | 62 | 19 | 4 | 39 |
| [Unbound Adversaries](../indice/UA.md) | 0 | 0 | 0 | 0 |
| [World Eaters](../indice/WE.md) | 36 | 6 | 0 | 30 |
| **Total** | **1.488** | **357** | **39** | **1.092** |

## Casos que exigem cuidado

- [Death Korps of Krieg](https://wahapedia.ru/wh40k11ed/factions/astra-militarum/Death-Korps-of-Krieg), ID 000002613. A página pertence à 11ª, mas aponta para uma expansão da 10ª. Verifique na GW quais regras foram adotadas ou substituídas. Um rótulo antigo, isoladamente, não proíbe a unidade.
- [Knight Destrier](https://wahapedia.ru/wh40k11ed/factions/imperial-knights/Knight-Destrier), ID 000004213. A ficha tem URL, mas o cruzamento de fonte não identificou a publicação. Confira o Faction Pack e os pontos antes de arbitrar.
- Example Wargear, ID 000003708. O exportador sinaliza a ficha como virtual. Mantenha o registro para referência técnica e não o ofereça como unidade.
- UA, Unbound Adversaries. A categoria está no exportador com zero fichas. Não presumir que existe um exército selecionável.

## Documentos históricos

O [manifesto da coleta](https://github.com/lecastus/40k-11th-ruleset-compilation/blob/e7890cd558ceae6162dbda94129d4887539762bf/indice/fontes.json) soma 22 CSVs, 35 páginas HTML incluindo Data Export, 1 planilha e 118 PDFs. Os PDFs incluem 27 referências do catálogo inicial e 91 documentos adicionais marcados para revisão. Esse número inclui várias datas do mesmo pacote e revisões que podem pertencer à edição anterior.

Sempre prefira um arquivo com identidade e vigência estabelecidas. Na base local, use `--fonte gw-necrons` para consultar o PDF conhecido de Necrons e `--fonte gw-core` para o livro de junho. Consulte as erratas separadamente. Use `--fonte revisar` somente para inspecionar o lote adicional. Quando o trecho vier de `gw-revisar-`, confira o arquivo, a capa e a regra substituída antes de confiar nele.
