# Auditoria do filtro de conteudo adulto no catalogo Steam

Data da checagem: 2026-11-30

Fonte consultada: o Parquet `FronkonGames/steam-games-dataset` usado na celula 1.1 do notebook `ModeloProjeto.ipynb`. A auditoria consultou os appIDs de referencia, aplicando as mesmas expressoes regulares de conteudo do notebook. Nenhuma descricao foi copiada para este relatorio.

## Resultado dos exemplos

Foram consultados 23 appIDs de referencia. Dezenove estao na fonte e 15 aparecem em `steam_tratado.parquet`. Quatro estao na fonte, mas nao no catalogo tratado:

| Jogo | appID | Genres na fonte | required_age | Regra que sinalizou | No catalogo tratado |
| --- | ---: | --- | ---: | --- | --- |
| Cyberpunk 2077 | 1091500 | RPG | 17 | `ADULT_NOTES` | Nao |
| The Witcher 3: Wild Hunt | 292030 | RPG | 17 | `ADULT_NOTES` | Nao |
| Amnesia: The Dark Descent | 57300 | Action, Adventure, Indie | 0 | `ADULT_NOTES` | Nao |
| Amnesia: Rebirth | 999220 | Adventure, Indie | 0 | `ADULT_NOTES` | Nao |

Nos quatro casos, `ADULT_EXPLICIT` nao encontrou correspondencia nos campos examinados; o sinal que os remove e o aviso em `notes`. Nenhum deles tem `Nudity` ou `Sexual Content` em `genres`. O filtro por idade esta desligado (`ADULT_MIN_AGE = None`).

Estes exemplos estavam no Parquet tratado: GTA IV, GTA V, Manhunt, Bully, Mortal Kombat X, Mortal Kombat 11, Mortal Kombat 1, Warframe, Dead by Daylight, Dying Light, Dying Light 2, God of War, God of War Ragnarok, Amnesia: A Machine for Pigs e Amnesia: The Bunker. Isso indica que a regra nao remove jogos apenas por serem violentos.

Os appIDs consultados para GTA III (12100), GTA Vice City (12110), GTA San Andreas (12120) e Mortal Kombat Komplete Edition (237110) nao apareceram na fonte. Portanto, esses casos nao foram removidos pelo filtro do notebook; a ausencia pode ser cobertura/identificador da fonte.

## Onde a regra removia os jogos

Na versao auditada, `ADULT_NOTES` procurava termos genericos de nudez/sexualidade em `notes`. Na etapa 2.4b, qualquer correspondencia em `aviso_notes` era combinada com os outros sinais para excluir a linha inteira:

```python
df = df[~(explicito | aviso_notes | por_idade)].copy()
```

Os contadores salvos no notebook antes da alteracao indicam 5.494 correspondencias no texto e 9.490 avisos em `notes`; esses grupos se sobrepoem. O filtro combinado reduziu o conjunto de 113.458 para 103.158 jogos, ou 10.300 linhas. O filtro por idade removeu zero linhas.

## Conclusao da auditoria

O filtro anterior confundia um aviso de conteudo maduro com prova de pornografia explicita. A alteracao experimental na branch separa:

- **conteudo pornografico explicito**, como criterio de exclusao;
- **aviso de nudez/sexualidade ou classificacao madura**, como sinal informativo que nao exclui automaticamente o jogo.

O notebook agora grava `has_mature_content_warning` como coluna booleana e exclui linhas apenas por `ADULT_EXPLICIT` ou pelo limiar de idade (que continua desligado, `ADULT_MIN_AGE = None`). Assim, os quatro jogos da tabela deixam de ser excluidos por `notes` e continuam sujeitos aos filtros restantes, como `STRICT` e deduplicacao.

O resultado sera salvo separadamente como `steam_tratado_filtro_experimental.parquet`; as celulas de treinamento continuam apontando para `steam_tratado.parquet`. Isso evita substituir ou consumir acidentalmente o baseline. O notebook ainda nao foi executado integralmente com a nova regra, portanto as contagens e a presenca final dos quatro jogos precisam ser confirmadas ao gerar o arquivo experimental. O catalogo de producao e os artefatos do modelo nao foram modificados.

## Como treinar e comparar o modelo experimental

Depois de executar as celulas de tratamento no Colab, baixe `steam_tratado_filtro_experimental.parquet` para `ml/artifacts/` sem renomear o baseline. A pipeline de treinamento aceita caminho de entrada e destino distintos:

```powershell
.\.venv\Scripts\python.exe ml\pipeline\02_treinar_modelo.py `
  --steam ml\artifacts\steam_tratado_filtro_experimental.parquet `
  --out ml\artifacts\modelo_filtro_experimental
```

Compare os casos proxy sem alterar os artefatos ou o relatorio do baseline:

```powershell
.\.venv\Scripts\python.exe ml\pipeline\05_benchmark_semantico.py `
  --model-dir ml\artifacts\modelo_filtro_experimental `
  --steam-parquet ml\artifacts\steam_tratado_filtro_experimental.parquet `
  --report ml\experiments\benchmark_filtro_experimental.md
```

Para testar o perfil real no site, inicie o backend com `MODEL_DIR_PATH` apontando para a pasta experimental e reinicie-o; o frontend nao precisa ser reconstruido. O caminho padrao continua sendo `ml/artifacts/modelo_final`, entao o baseline permanece preservado. Ainda falta gerar e treinar o arquivo experimental antes de comparar resultados reais.
