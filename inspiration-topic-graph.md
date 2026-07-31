---
title: Topic Graph
description: Interactive topic co-occurrence graph of a Twitter user's tweets: a constellation of topics you can explore, clicking any topic to read the real tweets behind it
thumbnail: inspiration-topic-graph.svg
format: v1
---

# Topic Graph

This file is the manifest for the **Topic Graph** inspiration (slug:
`topic-graph`). It is the one document a future agent reads to understand,
present, and adapt this inspiration. If you are an agent in a mind that was
created from this inspiration, this file is your script: read all of it, then
follow "How to adapt it" below.

## What it is

An interactive topic-constellation explorer for a Twitter user's archive. It
reads a precomputed co-occurrence graph of the topics in the archive and renders
it as a force-directed constellation: each node is a topic, sized by how often it
appears and colored by the community it clusters into. Clicking any topic opens a
drawer of the real tweets that mention it -- with like and retweet counts, dates,
and "open on X" links -- and you can search topics and pan/zoom to explore the
whole map. It answers "what does this person actually talk about, and how do
those themes connect?" without making you scroll a timeline: the constellation is
the overview, and every topic is a doorway back to the source tweets. The
screenshots and demo were captured against Visakan Veerasamy's public archive
(via the Community Archive, community-archive.org) -- 267k tweets distilled into
80 topics.

## How it works

The snapshot includes these paths (each is a repo-root-relative path copied
from the original mind onto a clean default-workspace-template base):

- `libs/topic_graph`

`libs/topic_graph` is the whole app: a small Flask web service (entry point
`topic-graph`) plus the single-page Cytoscape front end it serves from
`src/topic_graph/assets/index.html`. The service is served under
`/service/topic-graph/`. It has no database and makes no live third-party calls
at runtime -- it reads a precomputed dataset from its data directory (DATA_DIR,
the `TOPIC_GRAPH_DATA_DIR` env var, defaulting to `runtime/topic-graph/`):
`graph.json` (the nodes and edges of the constellation), `topic_tweets.json`
(which tweet ids belong to each topic), and `tweets.json` (the tweet records
themselves). The front end fetches `/api/graph` to draw the constellation and
`/api/topic/<topic>` to page through the real tweets behind a clicked topic.

At runtime the `topic-graph` supervisord program (in `supervisord.conf`) runs
the service on port 8086: it first calls `scripts/forward_port.py --url
http://localhost:8086 --name topic-graph` to register the `/service/topic-graph/`
proxy, then launches the app with `TOPIC_GRAPH_PORT=8086` so it binds the port
the proxy targets. The package is wired into the workspace in `pyproject.toml`
(a `topic-graph` dependency, a `libs/topic_graph` workspace member, and a
`topic-graph = { workspace = true }` source).

**Be honest about what ships:** neither the sample dataset nor the pipeline that
builds it is included in this snapshot (see "Holes"). Until an adopter drops a
dataset into DATA_DIR, the app still boots and serves an empty ("not_ready")
graph -- the constellation comes up blank rather than erroring.

## Prerequisites

Activation requirements: what the adopting agent must SET UP -- and must
INITIATE ITSELF during setup, before asking how to adapt -- for this
inspiration to run against the new user's own accounts/data. One line per
requirement, in this machine-readable form (greppable by `requires_`):

The running app makes NO live third-party calls -- it only reads the local
precomputed JSON dataset -- so it needs no latchkey permission and no secret to
run:

- requires_permission: none
- requires_secret: none

Building the dataset does require a Twitter / Community-Archive export of the
target account, but that is an offline data-prep step (see "Holes"), not a
runtime activation requirement -- the service itself boots and serves with no
external permissions or secrets.

## How to adapt it

Instructions for the NEXT agent -- the one adapting this inspiration into a
new mind. This is the `use-inspiration` skill's template path; in short:

1. Read this entire file first, especially "Prerequisites" and "Holes"
   below -- Prerequisites are your SETUP agenda, Holes are your ADAPTATION
   agenda.
2. Present the inspiration to the user in plain, non-technical language: what
   it is, what it does, and what it needs from them (name the Prerequisites).
3. Ask whether they want to use the same connectors (e.g. their own Slack).
   If YES: ACTIVATE FIRST -- initiate every `requires_permission` line NOW
   via a latchkey permission request (see the `latchkey` skill; the request
   opens the approval/login flow in the minds app), wire up any
   `requires_secret` values, start the services, and get the app showing
   THE USER'S OWN DATA. Done for a data-backed app means the user can open it
   and see their own data -- NOT that a service starts or an endpoint returns
   200. Then tell them it is live and to take a look.
4. Only AFTER that (or immediately, if they chose different connectors -- the
   swap is then the first adaptation) ask: "How do you want to adapt it?"
5. Work through each hole interactively, one at a time. Translate each into
   plain language, ask for a decision only when you genuinely need one, and
   resolve the obvious ones yourself.
6. When done, append a dated entry to "Adaptation history" below (never
   rewrite earlier entries) and commit.

## Holes

- **The dataset is not included.** No `graph.json`, `topic_tweets.json`, or
  `tweets.json` ships in this snapshot, so out of the box the app boots and
  serves an empty ("not_ready") constellation. A working replacement is a
  populated DATA_DIR (`runtime/topic-graph/` by default, or wherever
  `TOPIC_GRAPH_DATA_DIR` points): `graph.json` with the topic nodes/edges,
  `topic_tweets.json` mapping each topic to its tweet ids, and `tweets.json`
  holding the tweet records (text, created_at, favorite_count, retweet_count),
  built from the adopter's chosen account.
- **The data pipeline is not included.** The topic extraction and community
  detection that produced the sample constellation (267k tweets -> 80 topics)
  were done offline and are not part of this snapshot; there is no included
  script to regenerate the three JSON files. An adopter must reconstruct that
  step -- pull a Community Archive (community-archive.org) or Twitter export for
  the target account, extract topics, detect communities, and emit the three
  files in the shapes the API expects.
- **It targets one archive at a time.** The app serves a single precomputed
  dataset and the sample hardcodes `visakanv` in the "open on X" tweet links
  (`runner.py` builds `https://x.com/visakanv/status/<id>`). Adapting it to a
  different account means regenerating the data AND updating that username (or
  making it configurable / storing the handle per tweet); supporting multiple
  archives at once would require a larger change (per-archive DATA_DIRs or a
  selector).

## Adaptation history

Each mind that adapts this inspiration appends one dated entry below. Earlier
entries are never rewritten.
