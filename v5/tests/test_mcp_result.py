"""MCP result shaping: attachment bytes travel as one embedded resource."""

import base64
import json

from mcp import types

from ewsmcp.server import to_mcp_result


def test_plain_result_passes_through():
    result = {"ok": True, "items": [1, 2]}
    assert to_mcp_result(result) is result


def test_content_result_becomes_embedded_resource():
    payload = b"\x89PNG\r\n\x1a\nbytes"
    result = {
        "ok": True, "mode": "content", "name": "diagram 1.png",
        "size_bytes": len(payload), "content_type": "image/png",
        "content_base64": base64.b64encode(payload).decode("ascii"),
    }
    content, structured = to_mcp_result(result)
    assert "content_base64" not in structured
    assert structured["name"] == "diagram 1.png"
    text, resource = content
    assert isinstance(text, types.TextContent)
    assert "content_base64" not in json.loads(text.text)
    assert isinstance(resource, types.EmbeddedResource)
    blob = resource.resource
    assert isinstance(blob, types.BlobResourceContents)
    assert base64.b64decode(blob.blob) == payload
    assert blob.mimeType == "image/png"
    assert str(blob.uri).endswith("/diagram%201.png")


def test_content_result_without_type_defaults_to_octet_stream():
    result = {"ok": True, "mode": "content", "name": "x.bin",
              "content_type": None,
              "content_base64": base64.b64encode(b"x").decode("ascii")}
    content, _ = to_mcp_result(result)
    assert content[1].resource.mimeType == "application/octet-stream"
