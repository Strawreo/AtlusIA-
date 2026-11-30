"""Coleta uma amostra de tags atuais por jogo via SteamSpy e mede o mapeamento."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import time
import unicodedata
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ML_SOURCE = PROJECT_ROOT / "ml" / "src"
if str(ML_SOURCE) not in sys.path:
    sys.path.insert(0, str(ML_SOURCE))

from recomendador.mapeamentos import TAG_PARA_TERMOS  # noqa: E402

TAG_CATALOG_URL = "https://store.steampowered.com/tagdata/populartags/english"
STEAMSPY_URL = "https://steamspy.com/api.php?request=appdetails&appid={appid}"
CACHE_DIR = PROJECT_ROOT / "ml" / "artifacts" / "steamspy_cache"
REPORT_PATH = PROJECT_ROOT / "ml" / "experiments" / "steam_tags_coleta.md"
REQUEST_INTERVAL_SECONDS = 1.1


def normalizar_nome(nome: str) -> str:
    """Normaliza nomes para comparação exata, sem correspondência aproximada."""
    normalizado = unicodedata.normalize("NFKC", nome).casefold()
    return " ".join(normalizado.split())


def requisitar_json(url: str) -> object:
    request = Request(url, headers={"User-Agent": "AtlusIA-TagResearch/1.0"})
    try:
        with urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError) as exc:
        raise RuntimeError(f"Falha ao consultar {url}: {exc}") from exc


def ler_cache(caminho: Path) -> object:
    envelope = json.loads(caminho.read_text(encoding="utf-8"))
    return envelope["data"]


def salvar_cache(caminho: Path, data: object) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    envelope = {
        "fetched_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "data": data,
    }
    caminho.write_text(
        json.dumps(envelope, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def carregar_com_cache(caminho: Path, url: str, refresh: bool) -> object:
    if caminho.is_file() and not refresh:
        return ler_cache(caminho)
    data = requisitar_json(url)
    salvar_cache(caminho, data)
    return data


def carregar_catalogo_tags(refresh: bool) -> list[dict]:
    data = carregar_com_cache(
        CACHE_DIR / "popular_tags_english.json",
        TAG_CATALOG_URL,
        refresh,
    )
    if not isinstance(data, list):
        raise ValueError("O catálogo global de tags não retornou uma lista JSON.")
    return data


def carregar_jogo(appid: int, refresh: bool, ultima_consulta: float) -> tuple[dict, float]:
    cache_path = CACHE_DIR / f"appdetails_{appid}.json"
    if cache_path.is_file() and not refresh:
        data = ler_cache(cache_path)
    else:
        espera = REQUEST_INTERVAL_SECONDS - (time.monotonic() - ultima_consulta)
        if ultima_consulta and espera > 0:
            time.sleep(espera)
        data = requisitar_json(STEAMSPY_URL.format(appid=appid))
        ultima_consulta = time.monotonic()
        salvar_cache(cache_path, data)

    if not isinstance(data, dict) or int(data.get("appid", -1)) != appid:
        raise ValueError(f"Resposta inválida do SteamSpy para appID {appid}.")
    tags = data.get("tags")
    if tags == []:
        tags = {}
        data = {**data, "tags": tags}
    if not isinstance(tags, dict):
        raise ValueError(f"Resposta do SteamSpy sem tags válidas para appID {appid}.")
    return data, ultima_consulta


def montar_relatorio(catalogo: list[dict], jogos: list[dict]) -> str:
    nomes_catalogo = {
        normalizar_nome(str(tag["name"])): int(tag["tagid"])
        for tag in catalogo
        if isinstance(tag, dict) and "name" in tag and "tagid" in tag
    }
    nomes_mapeados = {normalizar_nome(nome) for nome in TAG_PARA_TERMOS}
    linhas = [
        "# Coleta exploratória de tags Steam",
        "",
        f"- Coletado em (UTC): {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
        f"- Tags no catálogo global em inglês: {len(nomes_catalogo):,}",
        "- Amostra: Warframe (230410) e GTA V (271590).",
        "- Fonte: SteamSpy `appdetails`; este teste mede tags atuais, não histórico.",
        "",
        "## Correspondência e cobertura",
        "",
        "| Jogo | Tags SteamSpy | No catálogo global | No mapeamento semântico |",
        "| --- | ---: | ---: | ---: |",
    ]

    for jogo in jogos:
        tags = jogo["tags"]
        nomes = [str(nome) for nome in tags]
        catalogadas = [
            nome for nome in nomes if normalizar_nome(nome) in nomes_catalogo
        ]
        mapeadas = [
            nome for nome in nomes if normalizar_nome(nome) in nomes_mapeados
        ]
        linhas.append(
            f"| {jogo.get('name', jogo['appid'])} ({jogo['appid']}) "
            f"| {len(nomes)} | {len(catalogadas)} | {len(mapeadas)} |"
        )

    for jogo in jogos:
        linhas.extend([
            "",
            f"## {jogo.get('name', jogo['appid'])} ({jogo['appid']})",
            "",
            "| Tag retornada pelo SteamSpy | Votos | ID no catálogo global | Mapeamento semântico |",
            "| --- | ---: | ---: | --- |",
        ])
        for nome, votos in sorted(
            jogo["tags"].items(),
            key=lambda item: (-int(item[1]), str(item[0]).casefold()),
        ):
            tagid = nomes_catalogo.get(normalizar_nome(str(nome)))
            mapeamento = (
                "sim" if normalizar_nome(str(nome)) in nomes_mapeados else "não"
            )
            nome_formatado = str(nome).replace("|", "\\|")
            linhas.append(
                f"| {nome_formatado} | {int(votos)} "
                f"| {tagid if tagid is not None else '—'} | {mapeamento} |"
            )

        sem_catalogo = [
            str(nome)
            for nome in jogo["tags"]
            if normalizar_nome(str(nome)) not in nomes_catalogo
        ]
        sem_mapeamento = [
            str(nome)
            for nome in jogo["tags"]
            if normalizar_nome(str(nome)) not in nomes_mapeados
        ]
        linhas.extend([
            "",
            f"- Sem correspondência exata no catálogo global: "
            f"{', '.join(sem_catalogo) if sem_catalogo else 'nenhuma'}.",
            f"- Sem entrada no mapeamento semântico atual: "
            f"{', '.join(sem_mapeamento) if sem_mapeamento else 'nenhuma'}.",
        ])

    linhas.extend([
        "",
        "## Limitações",
        "",
        "- A amostra de dois jogos valida o formato e os pontos de integração, não a cobertura do perfil inteiro.",
        "- O catálogo global é uma lista de tags populares; nomes ausentes não significam necessariamente que a tag seja inválida.",
        "- O SteamSpy retorna contagens de votos comunitários, que não são probabilidades nem ground truth.",
        "- O mapeamento é por nome normalizado exato; aliases devem ser adicionados explicitamente.",
        "",
    ])
    return "\n".join(linhas)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Coleta tags SteamSpy em cache e mede cobertura de mapeamento."
    )
    parser.add_argument(
        "--appids",
        nargs="+",
        type=int,
        default=[230410, 271590],
        help="Steam appIDs para a amostra (padrão: Warframe e GTA V).",
    )
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="Ignora o cache e consulta novamente as fontes.",
    )
    args = parser.parse_args()

    catalogo = carregar_catalogo_tags(args.refresh)
    jogos = []
    ultima_consulta = 0.0
    for appid in args.appids:
        jogo, ultima_consulta = carregar_jogo(
            appid,
            refresh=args.refresh,
            ultima_consulta=ultima_consulta,
        )
        jogos.append(jogo)

    relatorio = montar_relatorio(catalogo, jogos)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(relatorio, encoding="utf-8")
    print(f"Relatório salvo em: {REPORT_PATH}")
    print(f"Cache local: {CACHE_DIR}")
    print(relatorio)


if __name__ == "__main__":
    main()
