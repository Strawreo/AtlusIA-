"""Benchmark Nível 1 (parâmetros de inferência) do RecomendadorSemantico.

Avalia combinações de (alpha, beta, min_votos) sem retreinar o modelo,
usando os 8 casos proxy de franquias/adaptações cruzadas do notebook
ModeloProjeto.ipynb e medindo HitRate@10, MRR@10, HitRate@20 e MRR@20.

Uso:
    .venv\\Scripts\\python ml/pipeline/05_benchmark_semantico.py
    .venv\\Scripts\\python ml/pipeline/05_benchmark_semantico.py \
        --model-dir ml/artifacts/modelo_filtro_experimental \
        --steam-parquet ml/artifacts/steam_tratado_filtro_experimental.parquet \
        --report ml/experiments/benchmark_filtro_experimental.md
"""

import argparse
from pathlib import Path
import sys
import time
from datetime import datetime

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ML_SOURCE = PROJECT_ROOT / "ml" / "src"
if str(ML_SOURCE) not in sys.path:
    sys.path.insert(0, str(ML_SOURCE))

from recomendador.filmes_semantico import (  # noqa: E402
    DEFAULT_ALPHA,
    DEFAULT_BETA,
    DEFAULT_MIN_VOTOS,
    RecomendadorSemantico,
)

DEFAULT_MODEL_DIR = PROJECT_ROOT / "ml" / "artifacts" / "modelo_final"
DEFAULT_STEAM_PARQUET = PROJECT_ROOT / "ml" / "artifacts" / "steam_tratado.parquet"
DEFAULT_REPORT_PATH = PROJECT_ROOT / "ml" / "experiments" / "benchmark_semantico.md"

CASOS_PROXY = [
    ("Alien: Isolation", r"\bAlien\b|Aliens"),
    ("Batman: Arkham City", r"The Dark Knight|Batman"),
    ("Mad Max", r"Mad Max"),
    ("STAR WARS Jedi: Fallen Order", r"Star Wars"),
    ("Shadow of Mordor", r"Lord of the Rings|The Hobbit"),
    ("The Walking Dead", r"28 Days Later|Dawn of the Dead|Night of the Living Dead"),
    ("Deus Ex: Human Revolution|Detroit: Become Human", r"Blade Runner|Ghost in the Shell"),
    ("Red Dead Redemption 2", r"The Good, the Bad and the Ugly|Unforgiven|Django Unchained"),
]

ALPHAS = [0.0, 0.25, 0.50, 0.60, 0.70, 0.80, 0.90, 1.0]
BETAS = [0.0, 0.05, 0.10, 0.15, 0.25, 0.40]
MIN_VOTOS_LIST = [500, 1000, 5000, 10000]


def resolver_casos(
    rec: RecomendadorSemantico,
    steam_parquet: Path = DEFAULT_STEAM_PARQUET,
) -> list[tuple[int, str, str]]:
    """Resolve cada query de jogo para o appID presente no modelo."""
    if steam_parquet.is_file():
        steam_df = pd.read_parquet(steam_parquet, columns=["appID", "name", "total_reviews"])
        steam_df = steam_df[steam_df["appID"].isin(rec.appid_to_idx)]
    else:
        steam_df = rec.jogos.copy()
        steam_df["total_reviews"] = 0

    casos_validos: list[tuple[int, str, str]] = []
    for jogo_query, filme_rx in CASOS_PROXY:
        matches = steam_df[
            steam_df["name"].astype(str).str.contains(jogo_query, case=False, na=False)
        ].sort_values("total_reviews", ascending=False)
        if matches.empty:
            print(f"[aviso] Jogo não encontrado no catálogo: {jogo_query}")
            continue
        appid = int(matches.iloc[0]["appID"])
        nome_real = str(matches.iloc[0]["name"])
        casos_validos.append((appid, nome_real, filme_rx))
    return casos_validos


def avaliar_config(
    rec: RecomendadorSemantico,
    casos: list[tuple[int, str, str]],
    alpha: float,
    beta: float,
    top_k: int = 20,
) -> dict:
    """Executa o benchmark nos casos proxy e calcula HitRate@10/20 e MRR@10/20."""
    hits_10, rr_10 = [], []
    hits_20, rr_20 = [], []
    detalhes = []

    for appid, nome_jogo, filme_rx in casos:
        recs = rec.recomendar([appid], top_k=top_k, alpha=alpha, beta=beta)
        match = recs["title"].str.contains(filme_rx, case=False, na=False)

        if match.any():
            rank = int(np.argmax(match.to_numpy())) + 1
            filme_hit = str(recs.iloc[rank - 1]["title"])
        else:
            rank = None
            filme_hit = None

        if rank is not None and rank <= 10:
            hits_10.append(1)
            rr_10.append(1.0 / rank)
        else:
            hits_10.append(0)
            rr_10.append(0.0)

        if rank is not None and rank <= 20:
            hits_20.append(1)
            rr_20.append(1.0 / rank)
        else:
            hits_20.append(0)
            rr_20.append(0.0)

        detalhes.append({
            "jogo": nome_jogo,
            "rank": rank,
            "filme_encontrado": filme_hit,
            "top3": recs["title"].head(3).tolist(),
        })

    return {
        "hits_10": int(np.sum(hits_10)),
        "hit_rate_10": float(np.mean(hits_10)),
        "mrr_10": float(np.mean(rr_10)),
        "hits_20": int(np.sum(hits_20)),
        "hit_rate_20": float(np.mean(hits_20)),
        "mrr_20": float(np.mean(rr_20)),
        "detalhes": detalhes,
    }


def df_to_markdown(df: pd.DataFrame) -> str:
    """Formata um DataFrame como tabela Markdown sem depender de tabulate."""
    headers = [str(c) for c in df.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for _, row in df.iterrows():
        vals = [f"{v:.4f}" if isinstance(v, float) else str(v) for v in row]
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmarka e compara configurações do recomendador semântico.")
    parser.add_argument("--model-dir", type=Path, default=DEFAULT_MODEL_DIR, help="Diretório dos artefatos do modelo.")
    parser.add_argument(
        "--steam-parquet",
        type=Path,
        default=DEFAULT_STEAM_PARQUET,
        help="Catálogo Steam usado para resolver os casos proxy.",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=DEFAULT_REPORT_PATH,
        help="Relatório Markdown de saída.",
    )
    args = parser.parse_args()

    t0 = time.perf_counter()
    rec = RecomendadorSemantico(args.model_dir)
    votos_filmes = rec.filmes["votes"].fillna(0).to_numpy()
    casos = resolver_casos(rec, args.steam_parquet)

    print(f"\nModelo carregado em {time.perf_counter() - t0:.2f}s.")
    print(
        f"Catálogo: {len(rec.jogos):,} jogos, {len(rec.filmes):,} filmes, "
        f"{len(rec.vocab):,} termos compartilhados."
    )
    print(f"Casos proxy resolvidos ({len(casos)}/{len(CASOS_PROXY)}):")
    for appid, nome, rx in casos:
        print(f"  - [{appid}] {nome} -> /{rx}/")

    resultados = []
    t_grid = time.perf_counter()
    for min_votos in MIN_VOTOS_LIST:
        rec.elegivel_filme = (votos_filmes >= min_votos).astype(bool)
        n_elegiveis = int(rec.elegivel_filme.sum())
        for alpha in ALPHAS:
            for beta in BETAS:
                res = avaliar_config(rec, casos, alpha=alpha, beta=beta, top_k=20)
                resultados.append({
                    "min_votos": min_votos,
                    "filmes_elegiveis": n_elegiveis,
                    "alpha": alpha,
                    "beta": beta,
                    "hits_10": res["hits_10"],
                    "hit_rate_10": res["hit_rate_10"],
                    "mrr_10": res["mrr_10"],
                    "hits_20": res["hits_20"],
                    "hit_rate_20": res["hit_rate_20"],
                    "mrr_20": res["mrr_20"],
                })

    elapsed = time.perf_counter() - t_grid
    df = pd.DataFrame(resultados)
    df_sorted = df.sort_values(
        by=["hit_rate_10", "mrr_10", "hit_rate_20", "mrr_20"],
        ascending=[False, False, False, False],
    ).reset_index(drop=True)

    print(f"\nGrid search concluído: {len(df)} combinações em {elapsed:.2f}s.")

    cols_print = ["alpha", "beta", "min_votos", "hits_10", "hit_rate_10", "mrr_10", "hits_20", "hit_rate_20", "mrr_20"]
    print("\n=== TOP 10 MELHORES CONFIGURAÇÕES ===")
    print(df_sorted[cols_print].head(10).to_string(index=False))

    print("\n=== TOP 10 PIORES CONFIGURAÇÕES ===")
    print(df_sorted[cols_print].tail(10).to_string(index=False))

    base_mask = (df_sorted["alpha"] == 0.50) & (df_sorted["beta"] == 0.15) & (df_sorted["min_votos"] == 1000)
    print("\n=== BASELINE ORIGINAL (alpha=0.50, beta=0.15, min_votos=1000) ===")
    if base_mask.any():
        idx_base = int(df_sorted.index[base_mask][0])
        print(f"Posição no ranking geral: #{idx_base + 1} de {len(df_sorted)}")
        print(df_sorted.loc[base_mask, cols_print].to_string(index=False))

    best = df_sorted.iloc[0]
    worst = df_sorted.iloc[-1]

    configs_comparar = [
        ("Baseline original", 0.50, 0.15, 1000),
        (
            "Modelo selecionado provisoriamente",
            DEFAULT_ALPHA,
            DEFAULT_BETA,
            DEFAULT_MIN_VOTOS,
        ),
        ("Melhor", float(best["alpha"]), float(best["beta"]), int(best["min_votos"])),
        ("Pior", float(worst["alpha"]), float(worst["beta"]), int(worst["min_votos"])),
    ]

    detalhes_blocos = []
    for label, a, b, mv in configs_comparar:
        rec.elegivel_filme = (votos_filmes >= mv).astype(bool)
        res = avaliar_config(rec, casos, alpha=a, beta=b, top_k=20)
        detalhes_blocos.append((label, a, b, mv, res))
        print(f"\n--- Detalhes por jogo: {label} (alpha={a}, beta={b}, min_votos={mv}) ---")
        for d in res["detalhes"]:
            status = f"Rank #{d['rank']} ({d['filme_encontrado']})" if d["rank"] else "MISS"
            print(f"  * {d['jogo']:<35} -> {status} | Top-3: {d['top3']}")

    # Mantém o histórico de execuções em um único relatório.
    args.report.parent.mkdir(parents=True, exist_ok=True)
    with open(args.report, "a", encoding="utf-8") as f:
        f.write(
            "\n## Execução automatizada — "
            f"{datetime.now().astimezone().isoformat(timespec='seconds')}\n\n"
        )
        f.write(
            f"- **Catálogo do modelo:** {len(rec.jogos):,} jogos, "
            f"{len(rec.filmes):,} filmes e {len(rec.vocab):,} termos compartilhados\n"
        )
        f.write(f"- **Combinações testadas:** {len(df)} (`alpha` × `beta` × `min_votos`) em {elapsed:.2f}s\n")
        f.write(f"- **Casos proxy:** {len(casos)} pares jogo → filme esperado\n\n")
        f.write("### Top 10 Melhores Configurações\n\n")
        f.write(df_to_markdown(df_sorted[cols_print].head(10)) + "\n\n")
        f.write("### Top 10 Piores Configurações\n\n")
        f.write(df_to_markdown(df_sorted[cols_print].tail(10)) + "\n\n")
        if base_mask.any():
            idx_base = int(df_sorted.index[base_mask][0])
            f.write(f"### Baseline original (Posição #{idx_base + 1} de {len(df_sorted)})\n\n")
            f.write(df_to_markdown(df_sorted.loc[base_mask, cols_print]) + "\n\n")
        f.write("### Comparação por Caso\n\n")
        for label, a, b, mv, res in detalhes_blocos:
            f.write(f"#### {label} (`alpha={a}`, `beta={b}`, `min_votos={mv}`)\n\n")
            for d in res["detalhes"]:
                status = f"Rank #{d['rank']} (`{d['filme_encontrado']}`)" if d["rank"] else "MISS"
                f.write(f"- **{d['jogo']}**: {status} — Top-3: {', '.join(d['top3'])}\n")
            f.write("\n")

    print(f"\nRelatório atualizado em: {args.report}")


if __name__ == "__main__":
    main()
