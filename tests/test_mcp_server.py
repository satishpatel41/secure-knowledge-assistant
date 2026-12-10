import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ska.mcp_server import mcp  # noqa: E402


def test_mcp_exposes_three_required_tools():
    tools = asyncio.run(mcp.list_tools())
    names = {t.name for t in tools}
    assert names == {"search_knowledge", "get_document_section", "list_sources"}
