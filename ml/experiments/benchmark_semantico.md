# Benchmark Semântico — Histórico e Modelo Provisório

## Decisão atual

Para o teste manual no site, fica selecionado provisoriamente o modelo canônico já versionado:

- `MIN_OCORRENCIAS=5` (valor do pipeline que gerou os artefatos canônicos)
- `alpha=0.25`
- `beta=0.40`
- `min_votos=10000`
- Catálogo do modelo: **60.875 filmes**, **101.769 jogos** e **13.916 termos compartilhados**

Essa combinação teve o melhor MRR no benchmark completo executado sobre os artefatos canônicos. A seleção é provisória: foram usados apenas 7 casos proxy válidos, e o teste não mede diretamente as preferências de cada usuário.

## Histórico dos experimentos

### 1. Grid inicial sobre os artefatos canônicos

- **Modelo:** catálogo versionado com 60.875 filmes e vocabulário de 13.916 termos.
- **Pipeline correspondente:** `MIN_OCORRENCIAS=5`.
- **Grid:** 192 combinações (`alpha`, `beta`, `min_votos`).
- **Casos:** 7 dos 8 pares proxy foram resolvidos; Shadow of Mordor não foi encontrado no catálogo.
- **Melhor configuração:** `alpha=0.25`, `beta=0.40`, `min_votos=10000`.
- **Resultado:** HitRate@10 de **5/7 (71,43%)**, MRR@10 de **0,5893**; HitRate@20 também **5/7**.

O benchmark comparou a configuração com o baseline original (`0.50 / 0.15 / 1000`), que obteve HitRate@10 de **3/7 (42,86%)** e MRR@10 de **0,2619**.

### 2. Retreinamento exploratório com `MIN_OCORRENCIAS=7`

- Foi usado `ml/artifacts/filmes.parquet`, que contém **9.106 filmes TMDB**, com colunas como `generos`, `overview`, `vote_average` e `vote_count`.
- Esse catálogo é diferente do catálogo canônico de 60.875 filmes usado na primeira rodada.
- O grid de 192 combinações teve como melhor resultado `alpha=0.50`, `beta=0.25`, `min_votos=500`, com HitRate@10 de **6/7 (85,71%)** e MRR@10 de **0,6179**.
- Esse resultado **não é diretamente comparável** ao da primeira rodada: mudou a base de filmes, a quantidade de filmes elegíveis e o vocabulário (para 5.029 termos).

Por isso, a combinação `0.50 / 0.25 / 500` não foi declarada vencedora geral, apesar de liderar esse grid exploratório.

### 3. Testes de `MIN_OCORRENCIAS` no perfil pessoal

Foram retreinados modelos com limiares **6, 4, 3 e 2**, usando o mesmo catálogo TMDB de 9.106 filmes e mantendo fixos `alpha=0.25`, `beta=0.40`, `min_votos=10000`.

| `MIN_OCORRENCIAS` | Termos compartilhados |
| ---: | ---: |
| 6 | 5.611 |
| 4 | 7.494 |
| 3 | 9.207 |
| 2 | 12.109 |

As quatro configurações produziram a mesma ordem no perfil testado: *Interstellar*, *Guardians of the Galaxy*, *Deadpool*, *Avatar*, *The Avengers*, *Inception*, *The Dark Knight* e *Django Unchained*. Com `min_votos=10000`, havia apenas **8 filmes elegíveis** nesse catálogo.

Esse teste mostra que alterar apenas o limiar não mudou o ranking nesse cenário; não comprova que os limiares sejam equivalentes em geral.

### 4. Teste manual do grid exploratório no site

O perfil mostrou vários filmes de *O Senhor dos Anéis* no Top 10, com pouca ficção científica no topo e sem ação criminal destacada. Isso evidencia que o melhor resultado nos casos proxy não representou bem a preferência observada do usuário.

## Validação das fontes de filmes

- `ml/artifacts/modelo_final/catalogo_filmes.parquet`, na versão canônica, contém 60.875 linhas e as colunas requeridas pelo treinamento (`id`, `title`, `genres`, `description`, `release_date`, `rating`, `votes`). Ele é o snapshot limpo usado pelo modelo e fica como entrada para retreinamentos reproduzíveis.
- `ml/artifacts/filmes.parquet` é outra base: 9.106 filmes TMDB. Ela também contém `keywords` e `texto`, mas não é a base canônica do benchmark inicial.
- `ml/artifacts/filmes_tratado.parquet` foi criado durante os testes como uma conversão temporária da base TMDB de 9.106 linhas. Não era necessário para a aplicação nem substituía o snapshot canônico, então foi removido.
- O pipeline de treinamento agora registra `MIN_OCORRENCIAS` na configuração dos novos artefatos. Os artefatos canônicos antigos não guardavam esse parâmetro; o valor 5 é identificado pelo código do pipeline que os gerou.

### Validação do retreinamento sem sobrescrever o modelo ativo

- O treinamento foi executado em diretório temporário usando `catalogo_filmes.parquet`; carregou os **60.875 filmes** e concluiu sem erro.
- O `steam_tratado.parquet` local é ignorado pelo Git e contém **102.868 jogos**, enquanto o catálogo de jogos dos artefatos canônicos contém **101.769**. Há **1.099 appIDs** na fonte local ausentes do modelo ativo.
- Esse retreinamento temporário gerou **11.114 termos compartilhados**, não os **13.916** dos artefatos canônicos. Portanto, o catálogo completo de filmes é uma entrada válida, mas a combinação com a fonte Steam local atual **não reproduz** o modelo do benchmark.
- O modelo ativo não foi sobrescrito. Antes de promover ou retreinar os artefatos, é necessário identificar/recuperar a versão da fonte Steam usada para gerá-los; esta diferença não deve ser atribuída somente a `MIN_OCORRENCIAS`.

## Limitações e próximos passos

- O benchmark cobre somente 7 casos proxy e não avalia diversidade por franquia nem preferência individual.
- Os resultados de `MIN_OCORRENCIAS=7` e dos limiares 6/4/3/2 devem ser tratados como exploração sobre a base TMDB, não como comparação controlada com os artefatos canônicos.
- A próxima comparação de limiares deve manter fixa a mesma base completa de filmes e medir tanto os casos proxy quanto o perfil pessoal.

## Execução automatizada — 2026-11-30T15:25:47-03:00

- **Catálogo do modelo:** 101,769 jogos, 60,875 filmes e 13,916 termos compartilhados
- **Combinações testadas:** 192 (`alpha` × `beta` × `min_votos`) em 31.25s
- **Casos proxy:** 7 pares jogo → filme esperado

### Top 10 Melhores Configurações

| alpha | beta | min_votos | hits_10 | hit_rate_10 | mrr_10 | hits_20 | hit_rate_20 | mrr_20 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.2500 | 0.4000 | 10000.0000 | 5.0000 | 0.7143 | 0.5893 | 5.0000 | 0.7143 | 0.5893 |
| 0.0000 | 0.4000 | 10000.0000 | 5.0000 | 0.7143 | 0.5238 | 5.0000 | 0.7143 | 0.5238 |
| 0.2500 | 0.4000 | 500.0000 | 5.0000 | 0.7143 | 0.5179 | 5.0000 | 0.7143 | 0.5179 |
| 0.2500 | 0.4000 | 1000.0000 | 5.0000 | 0.7143 | 0.5179 | 5.0000 | 0.7143 | 0.5179 |
| 0.2500 | 0.4000 | 5000.0000 | 5.0000 | 0.7143 | 0.5179 | 5.0000 | 0.7143 | 0.5179 |
| 0.2500 | 0.2500 | 10000.0000 | 5.0000 | 0.7143 | 0.4940 | 5.0000 | 0.7143 | 0.4940 |
| 1.0000 | 0.4000 | 10000.0000 | 5.0000 | 0.7143 | 0.4623 | 5.0000 | 0.7143 | 0.4623 |
| 0.0000 | 0.4000 | 5000.0000 | 5.0000 | 0.7143 | 0.4524 | 5.0000 | 0.7143 | 0.4524 |
| 0.0000 | 0.4000 | 500.0000 | 5.0000 | 0.7143 | 0.4286 | 5.0000 | 0.7143 | 0.4286 |
| 0.0000 | 0.4000 | 1000.0000 | 5.0000 | 0.7143 | 0.4286 | 5.0000 | 0.7143 | 0.4286 |

### Top 10 Piores Configurações

| alpha | beta | min_votos | hits_10 | hit_rate_10 | mrr_10 | hits_20 | hit_rate_20 | mrr_20 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1.0000 | 0.0000 | 1000.0000 | 1.0000 | 0.1429 | 0.1429 | 2.0000 | 0.2857 | 0.1524 |
| 1.0000 | 0.0000 | 500.0000 | 1.0000 | 0.1429 | 0.1429 | 2.0000 | 0.2857 | 0.1508 |
| 0.9000 | 0.0000 | 5000.0000 | 1.0000 | 0.1429 | 0.1429 | 2.0000 | 0.2857 | 0.1508 |
| 0.0000 | 0.0000 | 5000.0000 | 1.0000 | 0.1429 | 0.1429 | 2.0000 | 0.2857 | 0.1504 |
| 0.0000 | 0.0000 | 500.0000 | 1.0000 | 0.1429 | 0.1429 | 1.0000 | 0.1429 | 0.1429 |
| 0.9000 | 0.0000 | 500.0000 | 1.0000 | 0.1429 | 0.1429 | 1.0000 | 0.1429 | 0.1429 |
| 0.0000 | 0.0000 | 1000.0000 | 1.0000 | 0.1429 | 0.1429 | 1.0000 | 0.1429 | 0.1429 |
| 0.9000 | 0.0000 | 1000.0000 | 1.0000 | 0.1429 | 0.1429 | 1.0000 | 0.1429 | 0.1429 |
| 1.0000 | 0.0500 | 500.0000 | 1.0000 | 0.1429 | 0.0714 | 2.0000 | 0.2857 | 0.0844 |
| 0.8000 | 0.0000 | 500.0000 | 1.0000 | 0.1429 | 0.0714 | 2.0000 | 0.2857 | 0.0816 |

### Baseline original (Posição #83 de 192)

| alpha | beta | min_votos | hits_10 | hit_rate_10 | mrr_10 | hits_20 | hit_rate_20 | mrr_20 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.5000 | 0.1500 | 1000.0000 | 3.0000 | 0.4286 | 0.2619 | 5.0000 | 0.7143 | 0.2833 |

### Comparação por Caso

#### Baseline original (`alpha=0.5`, `beta=0.15`, `min_votos=1000`)

- **Alien: Isolation**: Rank #3 (`Aliens`) — Top-3: Blade, They Live, Aliens
- **Batman: Arkham City - Game of the Year Edition**: Rank #1 (`The Dark Knight`) — Top-3: The Dark Knight, The Super Cops, Company
- **Mad Max**: MISS — Top-3: Zootopia, The Olsen Gang Sees Red, Unbelievable Adventures of Italians in Russia
- **STAR WARS Jedi: Fallen Order™**: Rank #2 (`Star Wars: Episode VI - Return of the Jedi`) — Top-3: Avengers: Infinity War, Star Wars: Episode VI - Return of the Jedi, Avengers: Endgame
- **The Walking Dead**: MISS — Top-3: We're Back! A Dinosaur's Story, Toy Story, Cloudy with a Chance of Meatballs
- **Detroit: Become Human**: Rank #17 (`Blade Runner`) — Top-3: Jurassic Park, Inception, Natural City
- **Red Dead Redemption 2**: Rank #11 (`The Good, the Bad and the Ugly`) — Top-3: Death Hunt, Die Hard with a Vengeance, The Warriors

#### Modelo selecionado provisoriamente (`alpha=0.25`, `beta=0.4`, `min_votos=10000`)

- **Alien: Isolation**: Rank #1 (`Alien`) — Top-3: Alien, Aliens, Akira
- **Batman: Arkham City - Game of the Year Edition**: Rank #1 (`The Dark Knight`) — Top-3: The Dark Knight, Léon: The Professional, Maharaja
- **Mad Max**: MISS — Top-3: Zootopia, Cat City, Kind Hearts and Coronets
- **STAR WARS Jedi: Fallen Order™**: Rank #1 (`Star Wars: Episode VI - Return of the Jedi`) — Top-3: Star Wars: Episode VI - Return of the Jedi, Avengers: Infinity War, Avengers: Endgame
- **The Walking Dead**: MISS — Top-3: Toy Story, Toy Story 3, Incredibles 2
- **Detroit: Become Human**: Rank #8 (`Blade Runner`) — Top-3: Inception, Jurassic Park, Star Wars: Episode VI - Return of the Jedi
- **Red Dead Redemption 2**: Rank #1 (`The Good, the Bad and the Ugly`) — Top-3: The Good, the Bad and the Ugly, The Dark Knight, K.G.F: Chapter 2

#### Melhor (`alpha=0.25`, `beta=0.4`, `min_votos=10000`)

- **Alien: Isolation**: Rank #1 (`Alien`) — Top-3: Alien, Aliens, Akira
- **Batman: Arkham City - Game of the Year Edition**: Rank #1 (`The Dark Knight`) — Top-3: The Dark Knight, Léon: The Professional, Maharaja
- **Mad Max**: MISS — Top-3: Zootopia, Cat City, Kind Hearts and Coronets
- **STAR WARS Jedi: Fallen Order™**: Rank #1 (`Star Wars: Episode VI - Return of the Jedi`) — Top-3: Star Wars: Episode VI - Return of the Jedi, Avengers: Infinity War, Avengers: Endgame
- **The Walking Dead**: MISS — Top-3: Toy Story, Toy Story 3, Incredibles 2
- **Detroit: Become Human**: Rank #8 (`Blade Runner`) — Top-3: Inception, Jurassic Park, Star Wars: Episode VI - Return of the Jedi
- **Red Dead Redemption 2**: Rank #1 (`The Good, the Bad and the Ugly`) — Top-3: The Good, the Bad and the Ugly, The Dark Knight, K.G.F: Chapter 2

#### Pior (`alpha=0.8`, `beta=0.0`, `min_votos=500`)

- **Alien: Isolation**: Rank #14 (`Aliens vs. Predator: Requiem`) — Top-3: Scouts Guide to the Zombie Apocalypse, Blade, The Face at the Window
- **Batman: Arkham City - Game of the Year Edition**: Rank #2 (`Batman Forever`) — Top-3: The Super Cops, Batman Forever, Batman and Robin
- **Mad Max**: MISS — Top-3: Unbelievable Adventures of Italians in Russia, PAW Patrol: The Mighty Movie, Ghost Chasers
- **STAR WARS Jedi: Fallen Order™**: MISS — Top-3: Paradise, The 355, I Am Sartana, Your Angel of Death
- **The Walking Dead**: MISS — Top-3: Chasing Amy, American Splendor, We're Back! A Dinosaur's Story
- **Detroit: Become Human**: MISS — Top-3: Natural City, The Host, The Beast
- **Red Dead Redemption 2**: MISS — Top-3: Sonny and Jed, Kites, I Am Number Four

