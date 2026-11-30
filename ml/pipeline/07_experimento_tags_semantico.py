"""Compara recomendações com e sem tags para uma pequena amostra de jogos."""

from datetime import datetime, timezone
import json
import math
from pathlib import Path
import sys
import warnings

import joblib
import numpy as np
from scipy import sparse
from sklearn.exceptions import InconsistentVersionWarning
from sklearn.preprocessing import normalize

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ML_SOURCE = PROJECT_ROOT / "ml" / "src"
if str(ML_SOURCE) not in sys.path:
    sys.path.insert(0, str(ML_SOURCE))

from recomendador.filmes_semantico import RecomendadorSemantico  # noqa: E402
from recomendador.mapeamentos import TAG_PARA_TERMOS, tags_para_texto  # noqa: E402

MODEL_DIR = PROJECT_ROOT / "ml" / "artifacts" / "modelo_final"
CACHE_DIR = PROJECT_ROOT / "ml" / "artifacts" / "steamspy_cache"
REPORT_PATH = PROJECT_ROOT / "ml" / "experiments" / "steam_tags_ab.md"
ALPHA = 0.25
BETA = 0.40
MIN_VOTOS = 10000
GAMMAS = (0.5, 1.0, 2.0)
TAG_SCORE_GAMMAS = (0.1, 0.25, 0.5, 1.0)
GENRE_TAG_GAMMAS = (0.5, 1.0, 2.0, 4.0)
TOP_K = 10

APP_IDS = {
    230410: "Warframe",
    271590: "GTA V",
}

TEST_PROFILES = {
    "Warframe (100 horas)": [{"appid": 230410, "horas": 100.0}],
    "GTA V (100 horas)": [{"appid": 271590, "horas": 100.0}],
    "Par sintético (100 horas cada)": [
        {"appid": 230410, "horas": 100.0},
        {"appid": 271590, "horas": 100.0},
    ],
}

TAG_PARA_GENEROS_EXPERIMENTAL = {
    "Action": ["Action"],
    "Crime": ["Crime"],
    "Sci-fi": ["Sci-Fi"],
    "Space": ["Sci-Fi"],
    "Shooter": ["Action"],
    "Ninja": ["Action"],
}


def carregar_tags(appid: int) -> dict[str, int]:
    path = CACHE_DIR / f"appdetails_{appid}.json"
    if not path.is_file():
        raise FileNotFoundError(
            f"Cache ausente para appID {appid}; execute primeiro "
            "06_coletar_tags_steamspy.py."
        )
    envelope = json.loads(path.read_text(encoding="utf-8"))
    tags = envelope["data"].get("tags")
    if tags == []:
        return {}
    if not isinstance(tags, dict):
        raise ValueError(f"Cache inválido para appID {appid}: campo tags ausente.")
    return {str(name): int(votes) for name, votes in tags.items()}


def carregar_vetorizador():
    artifact_path = MODEL_DIR / "artefatos_modelo.joblib"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", InconsistentVersionWarning)
        artifacts = joblib.load(artifact_path)
    vectorizer = artifacts.get("vectorizer")
    if vectorizer is None or not hasattr(vectorizer, "vocabulary_"):
        raise ValueError(f"Vetorizador ausente em {artifact_path}.")
    return vectorizer


def construir_vetor_tags(
    appid: int,
    tags: dict[str, int],
    vectorizer,
    shared_columns: np.ndarray,
    vocabulario_compartilhado: set[str],
) -> tuple[sparse.csr_matrix, dict]:
    pesos_log = {
        nome: math.log1p(max(votos, 0))
        for nome, votos in tags.items()
    }
    total_peso = sum(pesos_log.values())
    vetor = sparse.csr_matrix((1, len(shared_columns)), dtype=np.float64)
    tags_mapeadas = []
    termos_encontrados: set[str] = set()
    termos_ausentes: set[str] = set()
    peso_mapeado = 0.0
    preprocessar = vectorizer.build_preprocessor()
    tokenizar = vectorizer.build_tokenizer()

    for nome, votos in tags.items():
        if nome not in TAG_PARA_TERMOS:
            continue
        texto = tags_para_texto([nome])
        tokens = set(tokenizar(preprocessar(texto)))
        termos_ausentes.update(tokens - vocabulario_compartilhado)
        vetor_completo = vectorizer.transform([texto])
        vetor_compartilhado = normalize(vetor_completo[:, shared_columns])
        if vetor_compartilhado.nnz == 0:
            continue

        peso = pesos_log[nome] / total_peso if total_peso else 0.0
        vetor += vetor_compartilhado.multiply(peso)
        peso_mapeado += peso
        tags_mapeadas.append(nome)
        termos_encontrados.update(
            vectorizer.get_feature_names_out()[
                shared_columns[vetor_compartilhado.indices]
            ].tolist()
        )

    return vetor.tocsr(), {
        "appid": appid,
        "tags_mapeadas": tags_mapeadas,
        "termos_compartilhados": sorted(termos_encontrados),
        "peso_log_votos_mapeado": peso_mapeado,
        "termos_sem_vocabulario": sorted(termos_ausentes),
    }


def construir_vetor_generos_tags(
    tags: dict[str, int],
    classes: list[str],
) -> tuple[np.ndarray, list[str]]:
    pesos_log = {
        nome: math.log1p(max(votos, 0))
        for nome, votos in tags.items()
    }
    total_peso = sum(pesos_log.values())
    indices = {genre: i for i, genre in enumerate(classes)}
    vetor = np.zeros(len(classes), dtype=np.float64)
    tags_mapeadas = []

    for nome, votos in tags.items():
        generos = TAG_PARA_GENEROS_EXPERIMENTAL.get(nome, [])
        if not generos:
            continue
        peso = pesos_log[nome] / total_peso if total_peso else 0.0
        for genre in generos:
            if genre not in indices:
                raise ValueError(f"Gênero Steam não existente no modelo: {genre}")
            vetor[indices[genre]] += peso
        tags_mapeadas.append(nome)

    return normalize(vetor.reshape(1, -1)).ravel(), tags_mapeadas


def generos_do_filme(value) -> list[str]:
    if hasattr(value, "tolist"):
        return value.tolist()
    if isinstance(value, list):
        return value
    if isinstance(value, str):
        return [genre.strip() for genre in value.split(",") if genre.strip()]
    return []


def calcular_ranking(
    rec: RecomendadorSemantico,
    biblioteca: list[dict],
    vetores_tags: dict[int, sparse.csr_matrix],
    gamma: float,
) -> list[dict]:
    indices = []
    pesos = []
    appids = []
    for jogo in biblioteca:
        appid = int(jogo["appid"])
        if appid not in rec.appid_to_idx:
            raise ValueError(f"appID {appid} não existe no catálogo do modelo.")
        indices.append(rec.appid_to_idx[appid])
        pesos.append(np.log1p(max(float(jogo["horas"]), 0.0)) + 0.5)
        appids.append(appid)

    pesos_array = np.asarray(pesos, dtype=np.float32).reshape(-1, 1)
    vetor_texto = rec.X_jogos[indices].multiply(pesos_array).sum(axis=0)
    if gamma:
        for appid, peso in zip(appids, pesos, strict=True):
            vetor_texto += vetores_tags[appid].multiply(gamma * peso)
    u_texto = normalize(np.asarray(vetor_texto))
    u_genero = normalize(
        (rec.G_jogos[indices] * pesos_array).sum(axis=0, keepdims=True)
    )

    sim_texto = np.asarray(rec.X_filmes @ u_texto.T).ravel()
    sim_genero = (rec.G_filmes @ u_genero.T).ravel()
    score = (
        ALPHA * sim_texto
        + (1.0 - ALPHA) * sim_genero
        + BETA * rec.rating_norm
    )
    score = np.where(rec.elegivel_filme, score, -np.inf)

    k = min(TOP_K, int(rec.elegivel_filme.sum()))
    top_indices = np.argpartition(-score, k)[:k]
    top_indices = top_indices[np.argsort(-score[top_indices])]
    resultados = []
    for rank, index in enumerate(top_indices, start=1):
        resultados.append({
            "rank": rank,
            "id": str(rec.filmes.at[index, "id"]),
            "title": str(rec.filmes.at[index, "title"]),
            "genres": generos_do_filme(rec.filmes.at[index, "genres"]),
            "score": float(score[index]),
        })
    return resultados


def calcular_ranking_canal_tags(
    rec: RecomendadorSemantico,
    biblioteca: list[dict],
    vetores_tags: dict[int, sparse.csr_matrix],
    gamma_tags: float,
) -> list[dict]:
    indices = []
    pesos = []
    appids = []
    for jogo in biblioteca:
        appid = int(jogo["appid"])
        if appid not in rec.appid_to_idx:
            raise ValueError(f"appID {appid} não existe no catálogo do modelo.")
        indices.append(rec.appid_to_idx[appid])
        pesos.append(np.log1p(max(float(jogo["horas"]), 0.0)) + 0.5)
        appids.append(appid)

    pesos_array = np.asarray(pesos, dtype=np.float32).reshape(-1, 1)
    u_texto = normalize(
        np.asarray(rec.X_jogos[indices].multiply(pesos_array).sum(axis=0))
    )
    u_genero = normalize(
        (rec.G_jogos[indices] * pesos_array).sum(axis=0, keepdims=True)
    )
    vetor_tags = sparse.csr_matrix((1, len(rec.vocab)), dtype=np.float64)
    for appid, peso in zip(appids, pesos, strict=True):
        vetor_tags += vetores_tags[appid].multiply(peso)
    u_tags = normalize(vetor_tags)

    sim_texto = np.asarray(rec.X_filmes @ u_texto.T).ravel()
    sim_genero = (rec.G_filmes @ u_genero.T).ravel()
    sim_tags = (rec.X_filmes @ u_tags.T).toarray().ravel()
    score = (
        ALPHA * sim_texto
        + (1.0 - ALPHA) * sim_genero
        + BETA * rec.rating_norm
        + gamma_tags * sim_tags
    )
    score = np.where(rec.elegivel_filme, score, -np.inf)

    k = min(TOP_K, int(rec.elegivel_filme.sum()))
    top_indices = np.argpartition(-score, k)[:k]
    top_indices = top_indices[np.argsort(-score[top_indices])]
    return [
        {
            "rank": rank,
            "id": str(rec.filmes.at[index, "id"]),
            "title": str(rec.filmes.at[index, "title"]),
            "genres": generos_do_filme(rec.filmes.at[index, "genres"]),
            "score": float(score[index]),
        }
        for rank, index in enumerate(top_indices, start=1)
    ]


def calcular_ranking_canal_generos(
    rec: RecomendadorSemantico,
    biblioteca: list[dict],
    vetores_generos_tags: dict[int, np.ndarray],
    gamma_generos: float,
) -> list[dict]:
    indices = []
    pesos = []
    appids = []
    for jogo in biblioteca:
        appid = int(jogo["appid"])
        if appid not in rec.appid_to_idx:
            raise ValueError(f"appID {appid} não existe no catálogo do modelo.")
        indices.append(rec.appid_to_idx[appid])
        pesos.append(np.log1p(max(float(jogo["horas"]), 0.0)) + 0.5)
        appids.append(appid)

    pesos_array = np.asarray(pesos, dtype=np.float32).reshape(-1, 1)
    u_texto = normalize(
        np.asarray(rec.X_jogos[indices].multiply(pesos_array).sum(axis=0))
    )
    soma_generos = (rec.G_jogos[indices] * pesos_array).sum(axis=0)
    for appid, peso in zip(appids, pesos, strict=True):
        soma_generos += gamma_generos * peso * vetores_generos_tags[appid]
    u_genero = normalize(soma_generos.reshape(1, -1))

    sim_texto = np.asarray(rec.X_filmes @ u_texto.T).ravel()
    sim_genero = (rec.G_filmes @ u_genero.T).ravel()
    score = (
        ALPHA * sim_texto
        + (1.0 - ALPHA) * sim_genero
        + BETA * rec.rating_norm
    )
    score = np.where(rec.elegivel_filme, score, -np.inf)

    k = min(TOP_K, int(rec.elegivel_filme.sum()))
    top_indices = np.argpartition(-score, k)[:k]
    top_indices = top_indices[np.argsort(-score[top_indices])]
    return [
        {
            "rank": rank,
            "id": str(rec.filmes.at[index, "id"]),
            "title": str(rec.filmes.at[index, "title"]),
            "genres": generos_do_filme(rec.filmes.at[index, "genres"]),
            "score": float(score[index]),
        }
        for rank, index in enumerate(top_indices, start=1)
    ]


def markdown_escape(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ")


def main() -> None:
    rec = RecomendadorSemantico(
        MODEL_DIR,
        alpha=ALPHA,
        beta=BETA,
        min_votos=MIN_VOTOS,
    )
    vectorizer = carregar_vetorizador()
    shared_columns = np.asarray([
        vectorizer.vocabulary_[term]
        for term in rec.vocab
    ])
    vocabulario_compartilhado = {str(term).casefold() for term in rec.vocab}

    tags_por_appid = {
        appid: carregar_tags(appid)
        for appid in APP_IDS
    }
    vetores_tags = {}
    vetores_generos_tags = {}
    detalhes_tags = []
    for appid, tags in tags_por_appid.items():
        vetor, detalhe = construir_vetor_tags(
            appid,
            tags,
            vectorizer,
            shared_columns,
            vocabulario_compartilhado,
        )
        if appid not in rec.appid_to_idx:
            raise ValueError(f"appID {appid} não existe no catálogo do modelo.")
        vetores_tags[appid] = vetor
        vetor_generos, tags_generos_mapeadas = construir_vetor_generos_tags(
            tags,
            rec.classes,
        )
        vetores_generos_tags[appid] = vetor_generos
        detalhe["nome"] = APP_IDS[appid]
        detalhe["termos_no_vocabulario"] = int(vetor.nnz)
        detalhe["generos_mapeados"] = tags_generos_mapeadas
        detalhes_tags.append(detalhe)

    relatorio = [
        "# Experimento offline: recomendação com tags SteamSpy",
        "",
        f"- Gerado em (UTC): {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
        f"- Artefatos ativos: {len(rec.jogos):,} jogos, {len(rec.filmes):,} filmes, "
        f"{len(rec.vocab):,} termos compartilhados.",
        f"- Parâmetros de inferência: alpha={ALPHA}, beta={BETA}, min_votos={MIN_VOTOS}.",
        "- Amostra restrita a Warframe e GTA V; o perfil sintético não representa a biblioteca completa do usuário.",
        "- Experimento não altera nem salva os artefatos do modelo de produção.",
        "",
        "## Termos mapeados presentes no vocabulário",
        "",
        "| Jogo | Tags com mapeamento e termos utilizáveis | Features não nulas no vetor Steam | Peso logarítmico mapeado | Tokens individuais ausentes do vocabulário |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for detalhe in detalhes_tags:
        sem_vocab = ", ".join(detalhe["termos_sem_vocabulario"]) or "nenhum"
        relatorio.append(
            f"| {detalhe['nome']} | {len(detalhe['tags_mapeadas'])} | "
            f"{detalhe['termos_no_vocabulario']} | "
            f"{detalhe['peso_log_votos_mapeado']:.3f} | {markdown_escape(sem_vocab)} |"
        )

    relatorio.extend([
        "",
        "### Tags usadas por jogo",
        "",
    ])
    for detalhe in detalhes_tags:
        relatorio.append(
            f"- **{detalhe['nome']}**: {', '.join(detalhe['tags_mapeadas'])}."
        )
        relatorio.append(
            f"  Features encontradas no vocabulário compartilhado: "
            f"{', '.join(detalhe['termos_compartilhados']) or 'nenhuma'}."
        )

    relatorio.extend([
        "",
        "## Comparação de rankings",
        "",
        "- `gamma=0` é o ranking atual. Os valores positivos adicionam o vetor semântico derivado das tags ao texto dos jogos.",
        "- Cada tag mapeada foi transformada pelo vetorizador salvo do modelo; o vetor da tag é ponderado por `log(1 + votos)` relativo ao total de votos das tags do jogo.",
        "- Os valores de gamma são sondagens exploratórias, não parâmetros escolhidos por benchmark.",
        "",
        "| Perfil de teste | gamma | Sobreposição Top 10 com baseline | Action | Crime | Sci-Fi |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ])

    for nome_perfil, biblioteca in TEST_PROFILES.items():
        baseline = calcular_ranking(rec, biblioteca, vetores_tags, gamma=0.0)
        resultado_producao = rec.recomendar(biblioteca, top_k=TOP_K)
        if resultado_producao["id"].tolist() != [
            item["id"] for item in baseline
        ]:
            raise AssertionError(
                f"Ranking baseline do experimento divergiu do recomendador: {nome_perfil}"
            )
        titulos_baseline = {item["id"] for item in baseline}

        for gamma in (0.0, *GAMMAS):
            ranking = (
                baseline
                if gamma == 0.0
                else calcular_ranking(rec, biblioteca, vetores_tags, gamma)
            )
            sobreposicao = len(titulos_baseline.intersection(
                item["id"] for item in ranking
            ))
            contagens = {
                genre: sum(
                    genre in item["genres"]
                    for item in ranking
                )
                for genre in ("Action", "Crime", "Sci-Fi")
            }
            relatorio.append(
                f"| {nome_perfil} | {gamma:.1f} | {sobreposicao}/10 | "
                f"{contagens['Action']} | {contagens['Crime']} | "
                f"{contagens['Sci-Fi']} |"
            )
            relatorio.append("")
            relatorio.append(
                f"**Top 10 — {nome_perfil}, gamma={gamma:.1f}:** "
                + ", ".join(
                    f"{item['rank']}. {markdown_escape(item['title'])}"
                    for item in ranking
                )
            )
            relatorio.append("")

    relatorio.extend([
        "## Canal de similaridade de tags separado",
        "",
        "- Nesta variante, o score atual é mantido e soma-se `gamma_tags * sim_tags`, em que `sim_tags` compara o vetor agregado de tags com o texto dos filmes.",
        "- Os pesos são sondagens para verificar sensibilidade; não estão calibrados e o score pode ultrapassar a escala atual.",
        "",
        "| Perfil de teste | gamma_tags | Sobreposição Top 10 com baseline | Action | Crime | Sci-Fi |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ])
    for nome_perfil, biblioteca in TEST_PROFILES.items():
        baseline = calcular_ranking(rec, biblioteca, vetores_tags, gamma=0.0)
        baseline_ids = {item["id"] for item in baseline}
        for gamma_tags in (0.0, *TAG_SCORE_GAMMAS):
            ranking = (
                baseline
                if gamma_tags == 0.0
                else calcular_ranking_canal_tags(
                    rec,
                    biblioteca,
                    vetores_tags,
                    gamma_tags,
                )
            )
            sobreposicao = len(baseline_ids.intersection(
                item["id"] for item in ranking
            ))
            contagens = {
                genre: sum(genre in item["genres"] for item in ranking)
                for genre in ("Action", "Crime", "Sci-Fi")
            }
            relatorio.append(
                f"| {nome_perfil} | {gamma_tags:.2f} | {sobreposicao}/10 | "
                f"{contagens['Action']} | {contagens['Crime']} | "
                f"{contagens['Sci-Fi']} |"
            )
            relatorio.append("")
            relatorio.append(
                f"**Top 10 — {nome_perfil}, gamma_tags={gamma_tags:.2f}:** "
                + ", ".join(
                    f"{item['rank']}. {markdown_escape(item['title'])}"
                    for item in ranking
                )
            )
            relatorio.append("")

    relatorio.extend([
        "## Tags projetadas diretamente nos gêneros do modelo",
        "",
        "- Mapeamento exploratório e deliberadamente restrito: Action/Shooter/Ninja -> Action; Crime -> Crime; Sci-fi/Space -> Sci-Fi.",
        "- O vetor Steam por jogo usa a proporção de `log(1 + votos)` das tags mapeadas e é normalizado; `gamma_generos` controla sua contribuição ao centróide de gênero.",
        "- Tags como Open World e RPG foram omitidas por não terem correspondência inequívoca com um gênero cinematográfico.",
        "",
        "| Perfil de teste | gamma_generos | Sobreposição Top 10 com baseline | Action | Crime | Sci-Fi |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ])
    for nome_perfil, biblioteca in TEST_PROFILES.items():
        baseline = calcular_ranking(rec, biblioteca, vetores_tags, gamma=0.0)
        baseline_producao = rec.recomendar(biblioteca, top_k=TOP_K)
        if baseline_producao["id"].tolist() != [
            item["id"] for item in baseline
        ]:
            raise AssertionError(
                f"Ranking baseline divergiu do recomendador: {nome_perfil}"
            )
        baseline_ids = {item["id"] for item in baseline}
        for gamma_generos in (0.0, *GENRE_TAG_GAMMAS):
            ranking = (
                baseline
                if gamma_generos == 0.0
                else calcular_ranking_canal_generos(
                    rec,
                    biblioteca,
                    vetores_generos_tags,
                    gamma_generos,
                )
            )
            sobreposicao = len(baseline_ids.intersection(
                item["id"] for item in ranking
            ))
            contagens = {
                genre: sum(genre in item["genres"] for item in ranking)
                for genre in ("Action", "Crime", "Sci-Fi")
            }
            relatorio.append(
                f"| {nome_perfil} | {gamma_generos:.1f} | {sobreposicao}/10 | "
                f"{contagens['Action']} | {contagens['Crime']} | "
                f"{contagens['Sci-Fi']} |"
            )
            relatorio.append("")
            relatorio.append(
                f"**Top 10 — {nome_perfil}, gamma_generos={gamma_generos:.1f}:** "
                + ", ".join(
                    f"{item['rank']}. {markdown_escape(item['title'])}"
                    for item in ranking
                )
            )
            relatorio.append("")

    relatorio.extend([
        "## Interpretação",
        "",
        "- Este é um teste de sensibilidade em apenas dois jogos e três perfis sintéticos; não é uma avaliação do perfil Steam completo.",
        "- Mudanças no Top 10 mostram que o sinal chega ao ranking, mas não provam relevância ou qualidade. Inspecione os títulos e gêneros antes de escolher qualquer gamma.",
        "- A tabela `mapeamentos.py` ainda não é consumida pelo recomendador semântico de produção.",
        "- O canal separado usa o texto dos filmes como aproximação: o catálogo não possui tags Steam próprias para filmes.",
        "- A projeção em gêneros é uma hipótese de mapeamento manual e deve ser avaliada com mais jogos e perfis antes de ser considerada para produção.",
        "- Não foi retreinado nem sobrescrito nenhum artefato.",
        "",
    ])
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(relatorio), encoding="utf-8")
    print(f"Relatório salvo em: {REPORT_PATH}")


if __name__ == "__main__":
    main()
