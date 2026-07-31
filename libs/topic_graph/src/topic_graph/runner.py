"""Interactive topic co-occurrence graph of visakanv's tweets.

Serves a precomputed topic constellation (built offline into DATA_DIR by the
data pipeline) plus an API to fetch the real tweets behind any topic.

Persistent data (graph.json, topic_tweets.json, tweets.json) is read from
DATA_DIR, which defaults to ``runtime/topic-graph/`` but honors the
``TOPIC_GRAPH_DATA_DIR`` env var. Static assets (the page) ship alongside this
file under ``assets/``.
"""

import json
import os
from pathlib import Path

from flask import Flask, Response, jsonify, request
from werkzeug.serving import run_simple

DATA_DIR = Path(os.environ.get("TOPIC_GRAPH_DATA_DIR", "runtime/topic-graph"))
PORT = int(os.environ.get("TOPIC_GRAPH_PORT", "8082"))
ASSETS = Path(__file__).parent / "assets"

app = Flask("topic_graph", static_folder=None)

# Loaded lazily so the service boots even before the data pipeline has run.
_cache: dict = {}


def _load(name: str) -> dict:
    if name not in _cache:
        path = DATA_DIR / name
        if not path.exists():
            return {}
        _cache[name] = json.loads(path.read_text())
    return _cache[name]


@app.route("/")
def index() -> Response:
    return Response((ASSETS / "index.html").read_text(), mimetype="text/html")


@app.route("/api/graph")
def api_graph() -> Response:
    graph = _load("graph.json")
    if not graph:
        return jsonify({"error": "not_ready", "nodes": [], "edges": [], "meta": {}})
    return jsonify(graph)


@app.route("/api/topic/<path:topic>")
def api_topic(topic: str) -> Response:
    topic_ids = _load("topic_tweets.json")
    store = _load("tweets.json")
    ids = topic_ids.get(topic)
    if ids is None:
        return jsonify({"error": "unknown_topic", "topic": topic, "tweets": []}), 404
    try:
        limit = min(int(request.args.get("limit", 40)), 200)
        offset = max(int(request.args.get("offset", 0)), 0)
    except ValueError:
        limit, offset = 40, 0
    page = ids[offset : offset + limit]
    tweets = []
    for tid in page:
        rec = store.get(tid)
        if not rec:
            continue
        tweets.append({
            "tweet_id": tid,
            "text": rec["text"],
            "created_at": rec["created_at"],
            "favorite_count": rec["favorite_count"],
            "retweet_count": rec["retweet_count"],
            "url": f"https://x.com/visakanv/status/{tid}",
        })
    return jsonify({
        "topic": topic,
        "total": len(ids),
        "offset": offset,
        "limit": limit,
        "tweets": tweets,
    })


@app.route("/health")
def health() -> Response:
    return Response('{"status": "ok"}', mimetype="application/json")


def main() -> None:
    run_simple(
        "127.0.0.1", PORT, app, threaded=True, use_reloader=False, use_debugger=False
    )


if __name__ == "__main__":
    main()
