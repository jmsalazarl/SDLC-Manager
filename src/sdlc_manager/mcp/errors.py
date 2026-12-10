from __future__ import annotations

import functools
import json
import logging
from collections.abc import Awaitable, Callable
from typing import Any

from mcp.shared.exceptions import MCPError
from mcp_types import CallToolResult, TextContent

from ..domain.errors import ErrorCode, SdlcError

logger = logging.getLogger(__name__)

ToolFunction = Callable[..., Awaitable[dict[str, Any]]]


def error_result(code: ErrorCode, message: str, retryable: bool) -> CallToolResult:
    """Construye el resultado `is_error` con un payload estable y sin detalles internos."""
    payload = {"error_code": code.value, "message": message, "retryable": retryable}
    return CallToolResult(
        content=[
            TextContent(type="text", text=json.dumps(payload, ensure_ascii=False, sort_keys=True))
        ],
        structured_content=payload,
        is_error=True,
    )


def tool_errors(function: ToolFunction) -> ToolFunction:
    """Traduce los errores de una herramienta a un resultado MCP estructurado."""

    @functools.wraps(function)
    async def wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            return await function(*args, **kwargs)
        except MCPError:
            raise
        except SdlcError as error:
            return error_result(error.code, error.message, error.retryable)
        except Exception:
            # La traza queda solo en stderr; el cliente recibe un mensaje generico.
            logger.exception("Error inesperado en la herramienta %s", function.__name__)
            return error_result(ErrorCode.INTERNAL_ERROR, "Error interno del servidor", False)

    return wrapper
