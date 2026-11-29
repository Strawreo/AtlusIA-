"""Cliente para a API pública do TMDB (The Movie Database)."""

import logging
from typing import Any

import httpx

logger = logging.getLogger(__name__)


class TMDBService:
    """Busca metadados de filmes na API do TMDB, incluindo pôsteres."""

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.themoviedb.org/3",
        language: str = "en-US",
        timeout: float = 10.0,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.language = language
        self._client = httpx.AsyncClient(timeout=timeout)

    async def _get(
        self, path: str, extra_params: dict[str, Any] | None = None
    ) -> dict[str, Any] | None:
        """GET genérico no TMDB. Retorna o JSON ou None em qualquer falha."""
        params: dict[str, Any] = {
            "api_key": self.api_key,
            "language": self.language,
        }
        if extra_params:
            params.update(extra_params)

        try:
            response = await self._client.get(f"{self.base_url}{path}", params=params)
        except (httpx.HTTPError, ValueError, TypeError) as exc:
            logger.warning("TMDB %s falhou: %s", path, exc)
            return None

        if response.status_code != 200:
            logger.warning(
                "TMDB %s -> %s %s", path, response.status_code, response.text[:200]
            )
            return None

        try:
            return response.json()
        except ValueError as exc:
            logger.warning("TMDB %s devolveu JSON inválido: %s", path, exc)
            return None

    async def get_movie(self, tmdb_id: int | str) -> dict[str, Any] | None:
        """Retorna os dados do filme no idioma configurado (padrão en-US).

        Retorna None quando o filme não existe, a chave é inválida ou há erro de rede,
        para não quebrar o fluxo de recomendação.
        """
        try:
            movie_id = int(tmdb_id)
        except (ValueError, TypeError):
            return None
        return await self._get(f"/movie/{movie_id}")

    async def find_by_imdb_id(self, imdb_id: str) -> dict[str, Any] | None:
        """Busca filmes no TMDB a partir de um IMDb ID (tt...).

        Retorna o JSON do endpoint /find (com a lista `movie_results`) ou None
        em caso de erro.
        """
        if not imdb_id:
            return None
        return await self._get(f"/find/{imdb_id}", {"external_source": "imdb_id"})

    async def close(self) -> None:
        await self._client.aclose()