from __future__ import annotations

from flask import Blueprint, current_app, jsonify

from .config import load_tracked_artists
from .lastfm import LastFMConfigError, LastFMError, get_top_artists
from .schemas import ArtistMissingToNextResponse
from .swagger_docs import swag_from_doc

bp = Blueprint("api", __name__)


@bp.get("/health")
@swag_from_doc("health.yml")
def health() -> dict[str, str]:
    return {"status": "ok"}


def _build_lastfm_top_artists_response() -> ArtistMissingToNextResponse:
    username = str(current_app.config.get("LASTFM_USERNAME", ""))
    api_key = str(current_app.config.get("LASTFM_API_KEY", ""))
    tracked_artists = load_tracked_artists()

    artists_raw = get_top_artists(api_key=api_key, username=username, limit=1000)

    ranking = {str(artist["name"]).lower(): idx for idx, artist in enumerate(artists_raw)}
    playcounts = {str(artist["name"]).lower(): int(artist["playcount"]) for artist in artists_raw}
    missing_to_next: dict[str, int] = {}
    for artist in tracked_artists:
        artist_key = artist.lower()
        count = playcounts.get(artist_key, 0)

        position = ranking.get(artist_key)
        if position is None or position == 0:
            missing_to_next[artist] = 0
        else:
            previous_count = int(artists_raw[position - 1]["playcount"])
            missing_to_next[artist] = previous_count - count

    sorted_artists = sorted(
        tracked_artists,
        key=lambda artist: (-missing_to_next[artist], artist.lower()),
    )
    sorted_missing_to_next = {artist: missing_to_next[artist] for artist in sorted_artists}
    return ArtistMissingToNextResponse(user=username, missing_to_next=sorted_missing_to_next)


@bp.get("/lastfm/top-artists")
@swag_from_doc("lastfm_top_artists.yml")
def get_lastfm_top_artists() -> tuple[object, int] | object:
    try:
        response = _build_lastfm_top_artists_response()
    except LastFMConfigError as exc:
        return jsonify({"detail": str(exc)}), 500
    except LastFMError as exc:
        return jsonify({"detail": str(exc)}), 502

    return jsonify(response.model_dump())
