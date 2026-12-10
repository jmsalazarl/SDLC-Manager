# Diseño de los prerrequisitos técnicos

## Overview

Tres correcciones pequeñas y aisladas, cada una con causa verificada, un punto único de cambio y una prueba que falla antes y pasa después.

## Evento canónico (D-01 aceptada: `file_changed`)

```mermaid
flowchart LR
    IN[MCP, CLI, hook, YAML] --> N[normalize_event_name]
    N --> PE[PolicyEngine]
    N --> PR[PracticeEngine]
    N --> EP[SdlcEventProcessor]
```

- `normalize_event_name` vive en `domain/` con el diccionario `{"file_change": "file_changed"}`.
- `PolicyLoader` normaliza `trigger.event` al cargar; motores y procesador reciben siempre el nombre canónico.
- `get_applicable_rules` y `get_applicable_practices` normalizan la entrada antes de armar el contexto.

## Errores estructurados

- `SdlcError` define `code`, `message` y `retryable`; se conserva `ValueError` como segunda base para no romper `except ValueError`.
- Un decorador `@tool_errors` captura `SdlcError` y lanza `ToolError(json)`. Otras excepciones pasan al SDK, que responde con el error genérico.
- Códigos estables en mayúsculas: `PROJECT_NOT_FOUND`, `STORY_NOT_FOUND`, `POLICY_LOAD_ERROR`, `INVALID_ARGUMENT`, `CATALOG_REALM_MIXED`, `REALM_MISMATCH`.

## Transporte stdio

Ejecutar `tests/integration/test_mcp_protocol.py` contra `MCPServer.run("stdio")` como subproceso: apretón de manos, lista de herramientas y cierre por EOF. Si pasa, `main` llama a `server.run("stdio")` y se borra `stdio_transport.py`; si falla, se documenta la causa en un ADR (D-09).

## Pruebas

- Paridad entre caminos para ambos nombres de evento; alias en YAML.
- Protocolo: error de dominio, validación y error inesperado.
- `stdio` por subproceso.

## Correctness Properties

1. Cualquier alias válido produce el resultado del nombre canónico.
2. Un nombre desconocido nunca produce reglas por coincidencia parcial.
3. Un error de dominio nunca expone traza ni ruta.
4. Un error no previsto nunca se presenta como éxito.
