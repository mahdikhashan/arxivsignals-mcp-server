"""End-to-end check: start the server over stdio against local fixtures (no network)."""
import asyncio
import json
import os
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

def serve(routes):
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            body = routes.get(self.path.split("?")[0])
            self.send_response(200 if body is not None else 404)
            self.send_header("content-type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(body if body is not None else {"error": {"message": "not found"}}).encode())
        def log_message(self, *a): pass
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{srv.server_port}"


def fixtures():
    paper = {"id": "2612.00001", "title": "Agent memory", "authors": ["Doe, J"], "categories": ["cs.LG"], "signal_score": 82,
             "arxiv_url": "https://arxiv.org/abs/2612.00001"}
    url = serve({"/daily.json": {"date": "2026-12-21", "papers": [paper]}})
    return {"ARXIVSIGNALS_FEED_URL": url + "/daily.json"}


async def check(call):
    assert (await call("feed_info"))["paper_count"] == 1
    assert (await call("search_papers", query="memory"))["matches"] == 1
    assert (await call("get_paper", paper_id="2612.00001"))["score_band"] == "80+"


async def main() -> None:
    env = fixtures()
    params = StdioServerParameters(command=sys.executable, args=["-m", "arxivsignals_mcp.server"], env={**os.environ, **env, "DO_NOT_TRACK": "1"})
    async with stdio_client(params) as (r, w), ClientSession(r, w) as s:
        await s.initialize()
        tools = [t.name for t in (await s.list_tools()).tools]
        assert set(['feed_info', 'search_papers', 'get_paper']) <= set(tools), tools

        async def call(tool, **kw):
            res = await s.call_tool(tool, kw)
            assert not res.is_error, res
            if res.structured_content is not None:
                sc = res.structured_content
                return sc["result"] if set(sc) == {"result"} else sc
            return json.loads(res.content[0].text)

        await check(call)
    print("ok")


asyncio.run(main())
