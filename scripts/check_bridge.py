"""Verify the actual stdio transport and its allowlist from an unrelated cwd."""

import asyncio
import sys
import tempfile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    with tempfile.TemporaryDirectory() as cwd:
        params = StdioServerParameters(
            command=sys.argv[1], args=["-I", "-m", "brilliant.bridge"], cwd=cwd
        )
        async with stdio_client(params) as (reader, writer):
            async with ClientSession(reader, writer) as client:
                result = await client.initialize()
                assert result.serverInfo.name == "brilliant"
                tools = (await client.list_tools()).tools
                assert {t.name for t in tools} == {
                    "brilliant_context",
                    "brilliant_skill",
                }
                assert all(t.annotations.readOnlyHint for t in tools)
                for tool, args, want in [
                    (
                        "brilliant_context",
                        {"query": "code review regresiones"},
                        "code-reviewer",
                    ),
                    (
                        "brilliant_context",
                        {"query": "editar vídeo ffmpeg"},
                        "video-editor",
                    ),
                    (
                        "brilliant_context",
                        {"query": "automatizar webhook n8n"},
                        "automation",
                    ),
                    ("brilliant_skill", {"name": "engineering"}, "SKILL.md"),
                ]:
                    r = await client.call_tool(tool, args)
                    assert not r.isError and want in r.content[0].text
                    print(tool, want, len(r.content[0].text))
                bad = await client.call_tool(
                    "brilliant_skill", {"name": "../state.json"}
                )
                assert bad.isError
                print("MCP OK")


asyncio.run(main())
