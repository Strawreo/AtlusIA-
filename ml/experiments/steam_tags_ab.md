# Experimento offline: recomendação com tags SteamSpy

- Gerado em (UTC): 2026-11-30T20:34:09+00:00
- Artefatos ativos: 101,769 jogos, 60,875 filmes, 13,916 termos compartilhados.
- Parâmetros de inferência: alpha=0.25, beta=0.4, min_votos=10000.
- Amostra restrita a Warframe e GTA V; o perfil sintético não representa a biblioteca completa do usuário.
- Experimento não altera nem salva os artefatos do modelo de produção.

## Termos mapeados presentes no vocabulário

| Jogo | Tags com mapeamento e termos utilizáveis | Features não nulas no vetor Steam | Peso logarítmico mapeado | Tokens individuais ausentes do vocabulário |
| --- | ---: | ---: | ---: | --- |
| Warframe | 6 | 16 | 0.299 | nenhum |
| GTA V | 7 | 15 | 0.354 | spoof |

### Tags usadas por jogo

- **Warframe**: Action, RPG, Sci-fi, Space, Shooter, Ninja.
  Features encontradas no vocabulário compartilhado: action, adventure, alien, explosion, fantasy, fantasy adventure, fight, future, gun, japan, magic, ninja, samurai, shootout, space, spaceship.
- **GTA V**: Open World, Action, Crime, Shooter, Racing, Funny, Comedy.
  Features encontradas no vocabulário compartilhado: action, adventure, car, car racing, comedy, crime, explosion, fight, gangster, gun, heist, journey, mafia, racing, shootout.

## Comparação de rankings

- `gamma=0` é o ranking atual. Os valores positivos adicionam o vetor semântico derivado das tags ao texto dos jogos.
- Cada tag mapeada foi transformada pelo vetorizador salvo do modelo; o vetor da tag é ponderado por `log(1 + votos)` relativo ao total de votos das tags do jogo.
- Os valores de gamma são sondagens exploratórias, não parâmetros escolhidos por benchmark.

| Perfil de teste | gamma | Sobreposição Top 10 com baseline | Action | Crime | Sci-Fi |
| --- | ---: | ---: | ---: | ---: | ---: |
| Warframe (100 horas) | 0.0 | 10/10 | 9 | 0 | 1 |

**Top 10 — Warframe (100 horas), gamma=0.0:** 1. Attack on Titan the Movie: The Last Attack, 2. Spider-Man: Across the Spider-Verse, 3. Spider-Man: Into the Spider-Verse, 4. The Incredibles, 5. Dragon Ball Super: Broly, 6. How to Train Your Dragon, 7. Star Wars: Episode V - The Empire Strikes Back, 8. How to Train Your Dragon 2, 9. Ramayana: The Legend of Prince Rama, 10. Star Wars: Episode IV - A New Hope

| Warframe (100 horas) | 0.5 | 10/10 | 9 | 0 | 1 |

**Top 10 — Warframe (100 horas), gamma=0.5:** 1. Attack on Titan the Movie: The Last Attack, 2. Spider-Man: Across the Spider-Verse, 3. Spider-Man: Into the Spider-Verse, 4. The Incredibles, 5. Dragon Ball Super: Broly, 6. How to Train Your Dragon, 7. Star Wars: Episode V - The Empire Strikes Back, 8. How to Train Your Dragon 2, 9. Ramayana: The Legend of Prince Rama, 10. Star Wars: Episode IV - A New Hope

| Warframe (100 horas) | 1.0 | 10/10 | 9 | 0 | 1 |

**Top 10 — Warframe (100 horas), gamma=1.0:** 1. Attack on Titan the Movie: The Last Attack, 2. Spider-Man: Across the Spider-Verse, 3. Spider-Man: Into the Spider-Verse, 4. The Incredibles, 5. Dragon Ball Super: Broly, 6. How to Train Your Dragon, 7. Star Wars: Episode V - The Empire Strikes Back, 8. How to Train Your Dragon 2, 9. Ramayana: The Legend of Prince Rama, 10. Star Wars: Episode IV - A New Hope

| Warframe (100 horas) | 2.0 | 10/10 | 9 | 0 | 1 |

**Top 10 — Warframe (100 horas), gamma=2.0:** 1. Attack on Titan the Movie: The Last Attack, 2. Spider-Man: Across the Spider-Verse, 3. Spider-Man: Into the Spider-Verse, 4. The Incredibles, 5. Dragon Ball Super: Broly, 6. How to Train Your Dragon, 7. Star Wars: Episode V - The Empire Strikes Back, 8. How to Train Your Dragon 2, 9. Ramayana: The Legend of Prince Rama, 10. Star Wars: Episode IV - A New Hope

| GTA V (100 horas) | 0.0 | 10/10 | 0 | 0 | 0 |

**Top 10 — GTA V (100 horas), gamma=0.0:** 1. Anbe Sivam, 2. Happy Days, 3. Inside Out, 4. Stand by Me, 5. Up, 6. Sullivan's Travels, 7. Moonrise Kingdom, 8. Let the Right One In, 9. Amélie, 10. Toy Story

| GTA V (100 horas) | 0.5 | 10/10 | 0 | 0 | 0 |

**Top 10 — GTA V (100 horas), gamma=0.5:** 1. Anbe Sivam, 2. Happy Days, 3. Inside Out, 4. Stand by Me, 5. Sullivan's Travels, 6. Up, 7. Moonrise Kingdom, 8. Amélie, 9. Toy Story, 10. Let the Right One In

| GTA V (100 horas) | 1.0 | 9/10 | 0 | 0 | 0 |

**Top 10 — GTA V (100 horas), gamma=1.0:** 1. Anbe Sivam, 2. Happy Days, 3. Inside Out, 4. Stand by Me, 5. Sullivan's Travels, 6. Up, 7. Moonrise Kingdom, 8. Amélie, 9. Toy Story, 10. Ratatouille

| GTA V (100 horas) | 2.0 | 9/10 | 0 | 1 | 0 |

**Top 10 — GTA V (100 horas), gamma=2.0:** 1. Anbe Sivam, 2. Happy Days, 3. Inside Out, 4. Stand by Me, 5. Sullivan's Travels, 6. Amélie, 7. Up, 8. Moonrise Kingdom, 9. Toy Story, 10. Ernest & Celestine

| Par sintético (100 horas cada) | 0.0 | 10/10 | 6 | 0 | 0 |

**Top 10 — Par sintético (100 horas cada), gamma=0.0:** 1. Ramayana: The Legend of Prince Rama, 2. Attack on Titan the Movie: The Last Attack, 3. Spider-Man: Across the Spider-Verse, 4. Toy Story, 5. Spider-Man: Into the Spider-Verse, 6. Inside Out, 7. How to Train Your Dragon 2, 8. Toy Story 3, 9. Puss in Boots: The Last Wish, 10. Ratatouille

| Par sintético (100 horas cada) | 0.5 | 10/10 | 6 | 0 | 0 |

**Top 10 — Par sintético (100 horas cada), gamma=0.5:** 1. Ramayana: The Legend of Prince Rama, 2. Attack on Titan the Movie: The Last Attack, 3. Spider-Man: Across the Spider-Verse, 4. Toy Story, 5. Spider-Man: Into the Spider-Verse, 6. Inside Out, 7. How to Train Your Dragon 2, 8. Toy Story 3, 9. Puss in Boots: The Last Wish, 10. Ratatouille

| Par sintético (100 horas cada) | 1.0 | 10/10 | 6 | 0 | 0 |

**Top 10 — Par sintético (100 horas cada), gamma=1.0:** 1. Ramayana: The Legend of Prince Rama, 2. Attack on Titan the Movie: The Last Attack, 3. Spider-Man: Across the Spider-Verse, 4. Toy Story, 5. Spider-Man: Into the Spider-Verse, 6. Inside Out, 7. How to Train Your Dragon 2, 8. Toy Story 3, 9. Puss in Boots: The Last Wish, 10. Ratatouille

| Par sintético (100 horas cada) | 2.0 | 10/10 | 6 | 0 | 0 |

**Top 10 — Par sintético (100 horas cada), gamma=2.0:** 1. Ramayana: The Legend of Prince Rama, 2. Toy Story, 3. Spider-Man: Across the Spider-Verse, 4. Attack on Titan the Movie: The Last Attack, 5. Spider-Man: Into the Spider-Verse, 6. Inside Out, 7. How to Train Your Dragon 2, 8. Toy Story 3, 9. Puss in Boots: The Last Wish, 10. Ratatouille

## Canal de similaridade de tags separado

- Nesta variante, o score atual é mantido e soma-se `gamma_tags * sim_tags`, em que `sim_tags` compara o vetor agregado de tags com o texto dos filmes.
- Os pesos são sondagens para verificar sensibilidade; não estão calibrados e o score pode ultrapassar a escala atual.

| Perfil de teste | gamma_tags | Sobreposição Top 10 com baseline | Action | Crime | Sci-Fi |
| --- | ---: | ---: | ---: | ---: | ---: |
| Warframe (100 horas) | 0.00 | 10/10 | 9 | 0 | 1 |

**Top 10 — Warframe (100 horas), gamma_tags=0.00:** 1. Attack on Titan the Movie: The Last Attack, 2. Spider-Man: Across the Spider-Verse, 3. Spider-Man: Into the Spider-Verse, 4. The Incredibles, 5. Dragon Ball Super: Broly, 6. How to Train Your Dragon, 7. Star Wars: Episode V - The Empire Strikes Back, 8. How to Train Your Dragon 2, 9. Ramayana: The Legend of Prince Rama, 10. Star Wars: Episode IV - A New Hope

| Warframe (100 horas) | 0.10 | 9/10 | 9 | 0 | 1 |

**Top 10 — Warframe (100 horas), gamma_tags=0.10:** 1. Attack on Titan the Movie: The Last Attack, 2. Spider-Man: Across the Spider-Verse, 3. Spider-Man: Into the Spider-Verse, 4. The Incredibles, 5. Dragon Ball Super: Broly, 6. How to Train Your Dragon, 7. Star Wars: Episode V - The Empire Strikes Back, 8. How to Train Your Dragon 2, 9. Ramayana: The Legend of Prince Rama, 10. The Iron Giant

| Warframe (100 horas) | 0.25 | 9/10 | 9 | 0 | 1 |

**Top 10 — Warframe (100 horas), gamma_tags=0.25:** 1. Attack on Titan the Movie: The Last Attack, 2. Spider-Man: Across the Spider-Verse, 3. Spider-Man: Into the Spider-Verse, 4. The Iron Giant, 5. Star Wars: Episode V - The Empire Strikes Back, 6. The Incredibles, 7. How to Train Your Dragon, 8. Dragon Ball Super: Broly, 9. How to Train Your Dragon 2, 10. Ramayana: The Legend of Prince Rama

| Warframe (100 horas) | 0.50 | 9/10 | 9 | 0 | 1 |

**Top 10 — Warframe (100 horas), gamma_tags=0.50:** 1. Attack on Titan the Movie: The Last Attack, 2. Spider-Man: Across the Spider-Verse, 3. The Iron Giant, 4. Spider-Man: Into the Spider-Verse, 5. Star Wars: Episode V - The Empire Strikes Back, 6. Star Wars: Episode IV - A New Hope, 7. How to Train Your Dragon, 8. How to Train Your Dragon 2, 9. Dragon Ball Super: Broly, 10. The Incredibles

| Warframe (100 horas) | 1.00 | 7/10 | 7 | 0 | 0 |

**Top 10 — Warframe (100 horas), gamma_tags=1.00:** 1. The Iron Giant, 2. Spider-Man: Across the Spider-Verse, 3. Star Wars: Episode V - The Empire Strikes Back, 4. Attack on Titan the Movie: The Last Attack, 5. Star Wars: Episode IV - A New Hope, 6. Spider-Man: Into the Spider-Verse, 7. Spirited Away, 8. How to Train Your Dragon 2, 9. How to Train Your Dragon, 10. Neon Genesis Evangelion: The End of Evangelion

| GTA V (100 horas) | 0.00 | 10/10 | 0 | 0 | 0 |

**Top 10 — GTA V (100 horas), gamma_tags=0.00:** 1. Anbe Sivam, 2. Happy Days, 3. Inside Out, 4. Stand by Me, 5. Up, 6. Sullivan's Travels, 7. Moonrise Kingdom, 8. Let the Right One In, 9. Amélie, 10. Toy Story

| GTA V (100 horas) | 0.10 | 9/10 | 0 | 1 | 0 |

**Top 10 — GTA V (100 horas), gamma_tags=0.10:** 1. Anbe Sivam, 2. Happy Days, 3. Inside Out, 4. Stand by Me, 5. Sullivan's Travels, 6. Amélie, 7. Up, 8. Toy Story, 9. Moonrise Kingdom, 10. Ernest & Celestine

| GTA V (100 horas) | 0.25 | 8/10 | 0 | 1 | 0 |

**Top 10 — GTA V (100 horas), gamma_tags=0.25:** 1. Anbe Sivam, 2. Happy Days, 3. Stand by Me, 4. Inside Out, 5. Amélie, 6. Sullivan's Travels, 7. Ernest & Celestine, 8. Toy Story, 9. Interstate 60, 10. Moonrise Kingdom

| GTA V (100 horas) | 0.50 | 7/10 | 0 | 1 | 0 |

**Top 10 — GTA V (100 horas), gamma_tags=0.50:** 1. Anbe Sivam, 2. Stand by Me, 3. Happy Days, 4. Lage Raho Munna Bhai, 5. Amélie, 6. Ernest & Celestine, 7. Sullivan's Travels, 8. Inside Out, 9. Interstate 60, 10. Toy Story

| GTA V (100 horas) | 1.00 | 3/10 | 0 | 2 | 0 |

**Top 10 — GTA V (100 horas), gamma_tags=1.00:** 1. Lage Raho Munna Bhai, 2. Stand by Me, 3. Anbe Sivam, 4. The Sting, 5. In July, 6. Amélie, 7. Ernest & Celestine, 8. Who's Singin' Over There?, 9. Interstate 60, 10. From the Village to the City

| Par sintético (100 horas cada) | 0.00 | 10/10 | 6 | 0 | 0 |

**Top 10 — Par sintético (100 horas cada), gamma_tags=0.00:** 1. Ramayana: The Legend of Prince Rama, 2. Attack on Titan the Movie: The Last Attack, 3. Spider-Man: Across the Spider-Verse, 4. Toy Story, 5. Spider-Man: Into the Spider-Verse, 6. Inside Out, 7. How to Train Your Dragon 2, 8. Toy Story 3, 9. Puss in Boots: The Last Wish, 10. Ratatouille

| Par sintético (100 horas cada) | 0.10 | 10/10 | 6 | 0 | 0 |

**Top 10 — Par sintético (100 horas cada), gamma_tags=0.10:** 1. Ramayana: The Legend of Prince Rama, 2. Toy Story, 3. Spider-Man: Across the Spider-Verse, 4. Attack on Titan the Movie: The Last Attack, 5. Spider-Man: Into the Spider-Verse, 6. How to Train Your Dragon 2, 7. Inside Out, 8. Puss in Boots: The Last Wish, 9. Toy Story 3, 10. Ratatouille

| Par sintético (100 horas cada) | 0.25 | 10/10 | 6 | 0 | 0 |

**Top 10 — Par sintético (100 horas cada), gamma_tags=0.25:** 1. Toy Story, 2. Spider-Man: Into the Spider-Verse, 3. Ramayana: The Legend of Prince Rama, 4. Spider-Man: Across the Spider-Verse, 5. How to Train Your Dragon 2, 6. Attack on Titan the Movie: The Last Attack, 7. Inside Out, 8. Puss in Boots: The Last Wish, 9. Ratatouille, 10. Toy Story 3

| Par sintético (100 horas cada) | 0.50 | 8/10 | 6 | 1 | 0 |

**Top 10 — Par sintético (100 horas cada), gamma_tags=0.50:** 1. Toy Story, 2. Spider-Man: Into the Spider-Verse, 3. Ernest & Celestine, 4. How to Train Your Dragon 2, 5. Ramayana: The Legend of Prince Rama, 6. Puss in Boots: The Last Wish, 7. Spider-Man: Across the Spider-Verse, 8. Ratatouille, 9. How to Train Your Dragon: The Hidden World, 10. Inside Out

| Par sintético (100 horas cada) | 1.00 | 5/10 | 6 | 2 | 0 |

**Top 10 — Par sintético (100 horas cada), gamma_tags=1.00:** 1. Ernest & Celestine, 2. Toy Story, 3. Spider-Man: Into the Spider-Verse, 4. How to Train Your Dragon 2, 5. The Iron Giant, 6. How to Train Your Dragon: The Hidden World, 7. Puss in Boots: The Last Wish, 8. Ratatouille, 9. Zootopia, 10. Finding Nemo

## Tags projetadas diretamente nos gêneros do modelo

- Mapeamento exploratório e deliberadamente restrito: Action/Shooter/Ninja -> Action; Crime -> Crime; Sci-fi/Space -> Sci-Fi.
- O vetor Steam por jogo usa a proporção de `log(1 + votos)` das tags mapeadas e é normalizado; `gamma_generos` controla sua contribuição ao centróide de gênero.
- Tags como Open World e RPG foram omitidas por não terem correspondência inequívoca com um gênero cinematográfico.

| Perfil de teste | gamma_generos | Sobreposição Top 10 com baseline | Action | Crime | Sci-Fi |
| --- | ---: | ---: | ---: | ---: | ---: |
| Warframe (100 horas) | 0.0 | 10/10 | 9 | 0 | 1 |

**Top 10 — Warframe (100 horas), gamma_generos=0.0:** 1. Attack on Titan the Movie: The Last Attack, 2. Spider-Man: Across the Spider-Verse, 3. Spider-Man: Into the Spider-Verse, 4. The Incredibles, 5. Dragon Ball Super: Broly, 6. How to Train Your Dragon, 7. Star Wars: Episode V - The Empire Strikes Back, 8. How to Train Your Dragon 2, 9. Ramayana: The Legend of Prince Rama, 10. Star Wars: Episode IV - A New Hope

| Warframe (100 horas) | 0.5 | 4/10 | 8 | 0 | 5 |

**Top 10 — Warframe (100 horas), gamma_generos=0.5:** 1. Attack on Titan the Movie: The Last Attack, 2. Star Wars: Episode V - The Empire Strikes Back, 3. Star Wars: Episode IV - A New Hope, 4. Avengers: Endgame, 5. Neon Genesis Evangelion: The End of Evangelion, 6. Avengers: Infinity War, 7. My Hero Academia: Heroes Rising, 8. The Avengers, 9. Terminator 2: Judgment Day, 10. Spider-Man: Into the Spider-Verse

| Warframe (100 horas) | 1.0 | 3/10 | 8 | 0 | 6 |

**Top 10 — Warframe (100 horas), gamma_generos=1.0:** 1. The Avengers, 2. Avengers: Endgame, 3. Avengers: Infinity War, 4. Star Wars: Episode IV - A New Hope, 5. Terminator 2: Judgment Day, 6. Star Wars: Episode V - The Empire Strikes Back, 7. The Matrix, 8. Attack on Titan the Movie: The Last Attack, 9. Neon Genesis Evangelion: The End of Evangelion, 10. The Terminator

| Warframe (100 horas) | 2.0 | 1/10 | 10 | 0 | 8 |

**Top 10 — Warframe (100 horas), gamma_generos=2.0:** 1. The Avengers, 2. The Matrix, 3. Avengers: Infinity War, 4. Avengers: Endgame, 5. Terminator 2: Judgment Day, 6. X-Men: First Class, 7. Captain America: Civil War, 8. The Terminator, 9. Star Wars: Episode IV - A New Hope, 10. The Transformers: The Movie

| Warframe (100 horas) | 4.0 | 0/10 | 10 | 0 | 10 |

**Top 10 — Warframe (100 horas), gamma_generos=4.0:** 1. The Matrix, 2. The Avengers, 3. Captain America: Civil War, 4. X-Men: First Class, 5. Avengers: Infinity War, 6. Terminator 2: Judgment Day, 7. Avengers: Endgame, 8. The Matrix Reloaded, 9. The Terminator, 10. Deadpool

| GTA V (100 horas) | 0.0 | 10/10 | 0 | 0 | 0 |

**Top 10 — GTA V (100 horas), gamma_generos=0.0:** 1. Anbe Sivam, 2. Happy Days, 3. Inside Out, 4. Stand by Me, 5. Up, 6. Sullivan's Travels, 7. Moonrise Kingdom, 8. Let the Right One In, 9. Amélie, 10. Toy Story

| GTA V (100 horas) | 0.5 | 0/10 | 9 | 4 | 0 |

**Top 10 — GTA V (100 horas), gamma_generos=0.5:** 1. Ramayana: The Legend of Prince Rama, 2. Zootopia, 3. Bajrangi Bhaijaan, 4. Attack on Titan the Movie: The Last Attack, 5. Spider-Man: Into the Spider-Verse, 6. Thalapathi, 7. Hera Pheri, 8. Spider-Man: Across the Spider-Verse, 9. Big Hero 6, 10. Neon Genesis Evangelion: The End of Evangelion

| GTA V (100 horas) | 1.0 | 0/10 | 10 | 7 | 0 |

**Top 10 — GTA V (100 horas), gamma_generos=1.0:** 1. Thalapathi, 2. Hera Pheri, 3. Heat, 4. Baasha, 5. The Dark Knight, 6. Zootopia, 7. Kick-Ass, 8. Sherlock Jr., 9. Attack on Titan the Movie: The Last Attack, 10. Kung Fu Hustle

| GTA V (100 horas) | 2.0 | 0/10 | 10 | 10 | 0 |

**Top 10 — GTA V (100 horas), gamma_generos=2.0:** 1. Thalapathi, 2. The Gentlemen, 3. Baasha, 4. The Dark Knight, 5. Heat, 6. Kick-Ass, 7. White Heat, 8. Hera Pheri, 9. Flickering Lights, 10. Léon: The Professional

| GTA V (100 horas) | 4.0 | 0/10 | 10 | 10 | 0 |

**Top 10 — GTA V (100 horas), gamma_generos=4.0:** 1. The Gentlemen, 2. Thalapathi, 3. Baasha, 4. The Dark Knight, 5. Heat, 6. Tokyo Drifter, 7. White Heat, 8. Kill Bill: Vol. 1, 9. Avengement, 10. Kill Bill: Vol. 2

| Par sintético (100 horas cada) | 0.0 | 10/10 | 6 | 0 | 0 |

**Top 10 — Par sintético (100 horas cada), gamma_generos=0.0:** 1. Ramayana: The Legend of Prince Rama, 2. Attack on Titan the Movie: The Last Attack, 3. Spider-Man: Across the Spider-Verse, 4. Toy Story, 5. Spider-Man: Into the Spider-Verse, 6. Inside Out, 7. How to Train Your Dragon 2, 8. Toy Story 3, 9. Puss in Boots: The Last Wish, 10. Ratatouille

| Par sintético (100 horas cada) | 0.5 | 4/10 | 8 | 1 | 1 |

**Top 10 — Par sintético (100 horas cada), gamma_generos=0.5:** 1. Attack on Titan the Movie: The Last Attack, 2. Neon Genesis Evangelion: The End of Evangelion, 3. Spider-Man: Into the Spider-Verse, 4. Star Wars: Episode IV - A New Hope, 5. Star Wars: Episode V - The Empire Strikes Back, 6. Spider-Man: Across the Spider-Verse, 7. Ramayana: The Legend of Prince Rama, 8. The Incredibles, 9. Guardians of the Galaxy Vol. 3, 10. Zootopia

| Par sintético (100 horas cada) | 1.0 | 2/10 | 7 | 0 | 3 |

**Top 10 — Par sintético (100 horas cada), gamma_generos=1.0:** 1. Attack on Titan the Movie: The Last Attack, 2. Star Wars: Episode IV - A New Hope, 3. Neon Genesis Evangelion: The End of Evangelion, 4. Star Wars: Episode V - The Empire Strikes Back, 5. Avengers: Endgame, 6. Spider-Man: Into the Spider-Verse, 7. Avengers: Infinity War, 8. Raiders of the Lost Ark, 9. The Avengers, 10. Star Wars: Episode VI - Return of the Jedi

| Par sintético (100 horas cada) | 2.0 | 1/10 | 10 | 0 | 5 |

**Top 10 — Par sintético (100 horas cada), gamma_generos=2.0:** 1. The Matrix, 2. Star Wars: Episode IV - A New Hope, 3. The Avengers, 4. The Transformers: The Movie, 5. Avengers: Infinity War, 6. Avengers: Endgame, 7. Terminator 2: Judgment Day, 8. Raiders of the Lost Ark, 9. Attack on Titan the Movie: The Last Attack, 10. Indiana Jones and the Last Crusade

| Par sintético (100 horas cada) | 4.0 | 0/10 | 10 | 0 | 6 |

**Top 10 — Par sintético (100 horas cada), gamma_generos=4.0:** 1. The Matrix, 2. The Transformers: The Movie, 3. The Avengers, 4. War of the Arrows, 5. Star Wars: Episode IV - A New Hope, 6. Captain America: Civil War, 7. Avengers: Infinity War, 8. Terminator 2: Judgment Day, 9. X-Men: First Class, 10. Raiders of the Lost Ark

## Interpretação

- Este é um teste de sensibilidade em apenas dois jogos e três perfis sintéticos; não é uma avaliação do perfil Steam completo.
- Mudanças no Top 10 mostram que o sinal chega ao ranking, mas não provam relevância ou qualidade. Inspecione os títulos e gêneros antes de escolher qualquer gamma.
- A tabela `mapeamentos.py` ainda não é consumida pelo recomendador semântico de produção.
- O canal separado usa o texto dos filmes como aproximação: o catálogo não possui tags Steam próprias para filmes.
- A projeção em gêneros é uma hipótese de mapeamento manual e deve ser avaliada com mais jogos e perfis antes de ser considerada para produção.
- Não foi retreinado nem sobrescrito nenhum artefato.
