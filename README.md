# Warhammer 40.000 · consultor de regras da 11ª edição

Referência pessoal em português para **matched play**, com termos em inglês para localizar as regras. Consulte a data e a modalidade antes de usar uma resposta em torneio. Projeto independente, sem afiliação à Games Workshop.

| Quero… | Abrir |
|---|---|
| Resolver uma interação ou aprender as fases | [Guia de mesa, páginas e exemplos](docs/regras.md) |
| Ver como pontuar e preparar a partida | [Mission Deck 2026–27 e Event Companion](docs/matched-play.md) |
| Conhecer um exército | [Perfis das facções e capítulos](docs/faccoes.md) |
| Encontrar uma unidade | [Catálogo navegável por facção](indice/README.md) |
| Distinguir Legends, referências da 10ª e fichas virtuais | [Auditoria da primeira coleta](docs/auditoria.md) |
| Identificar a fonte e a última coleta | [Manifesto](indice/fontes.json) · [fontes iniciais](fontes.json) |
| Baixar a base completa para consulta pessoal | [Atualização e dicionário de dados](docs/atualizacao.md) |
| Orientar o agente do projeto | [Mapa AGENTS.md](AGENTS.md) · [consulta](.agents/skills/warhammer-40k-11/SKILL.md) · [atualização](.agents/skills/atualizar-warhammer-40k/SKILL.md) |

## Exemplo de resposta

**Rolei 7 na carga. Posso escolher uma unidade a 8″ porque basta terminar a 2″ dela?**

Não, se 7″ for sua distância máxima após modificadores. Primeiro determine quais alvos estão dentro dessa distância e a até 12″. Só depois verifique se o movimento termina em engajamento válido.

**Fonte** · [Core Rules, §§03.04, 11.02 e 11.04, pp. 36–37](https://assets.warhammer-community.com/eng_01-06_warhammer40k_new40k_core_rules-was6fbu1ix-hfewhmxyiy.pdf#page=36).

**Exemplo** · Com +1 na rolagem de 7, o máximo passa a 8″. O alvo a exatamente 8″ entra na seleção. Terreno, espaço e outras unidades ainda podem impedir a carga.

## Consulta offline

No Windows, com Python 3.10 ou mais recente, abra [Atualizar-40k.cmd](Atualizar-40k.cmd) na pasta do projeto para baixar e verificar o acervo pessoal. Se preferir usar o terminal, execute os comandos abaixo na raiz da cópia local. O primeiro comando baixa os arquivos. Os demais consultam a captura já criada. Para pesquisar o texto dos PDFs, tenha também o pdftotext disponível na primeira execução.

```powershell
python wh40k.py atualizar
python wh40k.py verificar
python wh40k.py ficha "Hearthkyn Warriors"
python wh40k.py buscar "Deep Strike" --fonte core
```

O repositório público guarda código, guias autorais e índices com links. A pasta `acervo-11/` é pessoal. O processo remoto usa uma cópia temporária para gerar o índice. Os arquivos integrais e o SQLite não são publicados.

## Autoridade e limites

Use [Warhammer Community](https://www.warhammer-community.com/en-gb/downloads/warhammer-40000/) e [Rules, Updates and Points](https://40k-rules.warhammer-community.com/en) para conferir a regra oficial, o FAQ, a vigência, os pontos e o texto de torneio. A [compilação](https://wahapedia.ru/wh40k11ed/the-rules/core-rules/) e a [exportação Wahapedia](https://wahapedia.ru/wh40k11ed/the-rules/data-export/) são índices auxiliares. **Powered by Wahapedia.** Marcas e textos de terceiros pertencem aos respectivos titulares.

As contagens do catálogo incluem material histórico, Legends e variantes. A presença de uma ficha não garante sua legalidade. Os guias exigem revisão após erratas. A coleta técnica, por si só, não faz essa revisão.
