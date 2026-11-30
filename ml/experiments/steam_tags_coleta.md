# Coleta exploratória de tags Steam

- Coletado em (UTC): 2026-11-30T20:16:04+00:00
- Tags no catálogo global em inglês: 429
- Amostra: Warframe (230410) e GTA V (271590).
- Fonte: SteamSpy `appdetails`; este teste mede tags atuais, não histórico.

## Correspondência e cobertura

| Jogo | Tags SteamSpy | No catálogo global | No mapeamento semântico |
| --- | ---: | ---: | ---: |
| Warframe (230410) | 20 | 20 | 6 |
| Grand Theft Auto V Legacy (271590) | 20 | 19 | 7 |

## Warframe (230410)

| Tag retornada pelo SteamSpy | Votos | ID no catálogo global | Mapeamento semântico |
| --- | ---: | ---: | --- |
| Free to Play | 16183 | 113 | não |
| Looter Shooter | 15356 | 353880 | não |
| Action RPG | 15302 | 4231 | não |
| Third-Person Shooter | 15237 | 3814 | não |
| Action | 15148 | 19 | sim |
| RPG | 15072 | 122 | sim |
| Third Person | 15045 | 1697 | não |
| Massively Multiplayer | 8276 | 128 | não |
| Online Co-Op | 8238 | 3843 | não |
| Character Customization | 8229 | 4747 | não |
| Co-op | 8070 | 1685 | não |
| PvE | 8007 | 6730 | não |
| Sci-fi | 7960 | 3942 | sim |
| Singleplayer | 7952 | 4182 | não |
| Space | 7881 | 1755 | sim |
| Lore-Rich | 7850 | 3854 | não |
| Shooter | 7847 | 1774 | sim |
| Hack and Slash | 7827 | 1646 | não |
| Parkour | 7819 | 4036 | não |
| Ninja | 7778 | 1688 | sim |

- Sem correspondência exata no catálogo global: nenhuma.
- Sem entrada no mapeamento semântico atual: Free to Play, Looter Shooter, Action RPG, Third-Person Shooter, Third Person, Massively Multiplayer, Online Co-Op, Character Customization, Co-op, PvE, Singleplayer, Lore-Rich, Hack and Slash, Parkour.

## Grand Theft Auto V Legacy (271590)

| Tag retornada pelo SteamSpy | Votos | ID no catálogo global | Mapeamento semântico |
| --- | ---: | ---: | --- |
| Open World | 32676 | 1695 | sim |
| Action | 23557 | 19 | sim |
| Multiplayer | 21773 | 3859 | não |
| Crime | 19442 | 6378 | sim |
| Automobile Sim | 18788 | 1100687 | não |
| Third Person | 18682 | 1697 | não |
| First-Person | 18291 | 3839 | não |
| Mature | 15317 | — | não |
| Shooter | 14971 | 1774 | sim |
| Adventure | 13658 | 21 | não |
| Singleplayer | 12528 | 4182 | não |
| Third-Person Shooter | 12002 | 3814 | não |
| Racing | 11591 | 699 | sim |
| Co-op | 10287 | 1685 | não |
| Sandbox | 10014 | 3810 | não |
| Atmospheric | 9945 | 4166 | não |
| Funny | 9411 | 4136 | sim |
| Great Soundtrack | 8745 | 1756 | não |
| Comedy | 8613 | 1719 | sim |
| Moddable | 7098 | 1669 | não |

- Sem correspondência exata no catálogo global: Mature.
- Sem entrada no mapeamento semântico atual: Multiplayer, Automobile Sim, Third Person, First-Person, Mature, Adventure, Singleplayer, Third-Person Shooter, Co-op, Sandbox, Atmospheric, Great Soundtrack, Moddable.

## Limitações

- A amostra de dois jogos valida o formato e os pontos de integração, não a cobertura do perfil inteiro.
- O catálogo global é uma lista de tags populares; nomes ausentes não significam necessariamente que a tag seja inválida.
- O SteamSpy retorna contagens de votos comunitários, que não são probabilidades nem ground truth.
- O mapeamento é por nome normalizado exato; aliases devem ser adicionados explicitamente.
