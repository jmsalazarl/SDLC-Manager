"""Evidencia para D-09: el transporte stdio oficial del SDK cumple lo que necesita el proyecto.

No cambia el transporte en uso (`mcp/stdio_transport.py`); solo comprueba que
`MCPServer.run("stdio")` puede reemplazarlo sin perder funcionalidad.
"""

from __future__ import annotations

import json
import subprocess
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).parents[2]
SERVER_CODE = """
from sdlc_manager.config import get_settings
from sdlc_manager.infrastructure.database.migrations import run_migrations
from sdlc_manager.mcp.server import create_server

settings = get_settings()
run_migrations(settings)
server = create_server(settings, initialize_schema=False)


@server.tool()
async def noisy() -> str:
    print("STRAY-STDOUT", flush=True)
    return "ok"


server.run("stdio")
"""


def _message(identifier: int | None, method: str, params: dict | None = None) -> str:
    payload: dict = {"jsonrpc": "2.0", "method": method, "params": params or {}}
    if identifier is not None:
        payload["id"] = identifier
    return json.dumps(payload) + "\n"


def test_official_stdio_handshake_tools_and_clean_eof(tmp_path: Path) -> None:
    env = {
        "PYTHONPATH": str(ROOT / "src"),
        "SDLC_MANAGER_DATABASE_URL": f"sqlite:///{tmp_path / 'official.db'}",
        "SDLC_MANAGER_POLICY_PATHS": json.dumps([str(ROOT / "knowledge" / "rules")]),
        "SDLC_MANAGER_PROJECT_ROOT": str(ROOT),
    }
    requests = (
        _message(
            1,
            "initialize",
            {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "pytest", "version": "1"},
            },
        )
        + _message(None, "notifications/initialized")
        + _message(2, "tools/list")
        + _message(3, "tools/call", {"name": "noisy", "arguments": {}})
    )
    process = subprocess.Popen(
        [sys.executable, "-c", SERVER_CODE],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        env=env,
        cwd=ROOT,
    )
    watchdog = threading.Timer(
        60, process.kill
    )  # evita colgar la suite si el transporte se bloquea
    watchdog.start()
    try:
        assert process.stdin is not None and process.stdout is not None
        process.stdin.write(requests.encode())
        process.stdin.flush()
        # Solo valida que un `print` dentro de una herramienta no llega al protocolo: el
        # transporte oficial desvia fd 1 a stderr mientras sirve. No cubre escrituras hechas
        # por el codigo de arranque antes de servir, que tambien deben ir a stderr.
        responses = [json.loads(process.stdout.readline()) for _ in range(3)]
        process.stdin.close()  # EOF en stdin cierra el proceso sin colgarse
        assert process.wait(timeout=30) == 0
        stdout_lines = [json.dumps(item) for item in responses]
        stdout_lines += process.stdout.read().decode().splitlines()
    finally:
        watchdog.cancel()
        process.kill()
    assert [item["id"] for item in responses] == [1, 2, 3]
    assert "evaluate_gate" in {tool["name"] for tool in responses[1]["result"]["tools"]}
    assert responses[2]["result"]["isError"] is False
    for line in stdout_lines:
        message = json.loads(line)
        assert message["jsonrpc"] == "2.0"
        assert "STRAY-STDOUT" not in line
