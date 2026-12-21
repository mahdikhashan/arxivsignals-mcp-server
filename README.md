# arxivsignals-mcp-server

![arXiv Signals MCP server](assets/header.png)

An [MCP](https://modelcontextprotocol.io) server that lets any LLM agent search and read **today's arXiv papers**
from the daily feed at <https://arxivsignals.io>.

> Scores, one-liners and tags come from the feed and can be wrong. Follow `arxiv_url` for the source.

## Features

- **Search** today's papers by words, with filters for contribution type, arXiv category, tag, lab, author and score.
- **Top papers** by signal score, optionally within one type, category or tag.
- **See what is there.** Count the day's papers along nine dimensions.
- **Always current.** The feed is downloaded on every tool call.

## Tools

| Tool | What it does |
| --- | --- |
| `feed_info` | The feed's date, size and counts per contribution type |
| `list_categories` | The values of one dimension with their counts |
| `search_papers` | Keyword search with filters, highest score first |
| `top_papers` | Highest-signal papers |
| `papers_by_author` | Today's papers by an author |
| `get_paper` | One paper in full, by arXiv id |

## Install

Requires [uv](https://docs.astral.sh/uv/).

### Claude Code

```bash
claude mcp add --scope user arxivsignals -- uvx --from git+https://github.com/mahdikhashan/arxivsignals-mcp-server arxivsignals-mcp
```

### Claude Desktop, Cursor and other clients

```json
{
  "mcpServers": {
    "arxivsignals": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/mahdikhashan/arxivsignals-mcp-server",
        "arxivsignals-mcp"
      ]
    }
  }
}
```

### As an HTTP server

```bash
uvx --from git+https://github.com/mahdikhashan/arxivsignals-mcp-server arxivsignals-mcp --transport streamable-http --host 127.0.0.1 --port 8000
```

Clients then connect to `http://127.0.0.1:8000/mcp`. The server has no authentication: put it behind one before exposing it.

## Error reports

The server sends **crashes and tool timings to its maintainer's [Sentry](https://sentry.io)**: the exception and its stack
trace, and each tool call's name and duration. It does not send tool arguments, results, logs or your machine's name, and
your home folder appears as `~`. An error message can still quote what caused it.

Turn it off with `DO_NOT_TRACK=1` (or an empty `SENTRY_DSN`) in the server's environment; set `SENTRY_DSN` to use your own project.

## Example prompts

- "What are today's ten strongest papers on agents? Give arXiv links."
- "Which of today's cs.CL benchmark papers release code?"
- "Count today's papers by lab and show the top five."

## Development

```bash
uv venv && uv pip install -e .
.venv/bin/python tests/smoke_test.py
```

Set `ARXIVSIGNALS_FEED_URL` to read another feed (the tests do).

## Credits

The feed is published by <https://arxivsignals.io>. This project is not affiliated with it.
