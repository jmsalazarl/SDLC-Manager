# Implementation Plan: Contexto de tarea

## Tasks

- [ ] 1. Esquemas de entrada y salida
  - `TaskContextInput` y `TaskContext` con Pydantic estricto y validación de rutas.
  - _Requerimiento: Requirement 3_
  - _Capa: Aplicación_
  - _Depende de: ninguno_

- [ ] 2. `TaskContextComposer`
  - [ ] 2.1 Reglas, prácticas, experiencias y gates reutilizando servicios existentes.
  - [ ] 2.2 Perfil, steerings y skills con el selector de SPEC-013.
  - [ ] 2.3 Prioridad, presupuesto, `omitted` y `warnings`.
  - _Requerimiento: Requirement 1, Requirement 2, Requirement 4_
  - _Capa: Aplicación_
  - _Depende de: 1_

- [ ] 3. Herramienta MCP `get_task_context` y comando `sdlc-manager context`
  - Formato `json` y `hook`; resolución de proyecto desde `.sdlc-manager/config.json`.
  - _Requerimiento: Requirement 1, Requirement 5_
  - _Capa: MCP / CLI_
  - _Depende de: 2_

- [ ] 4. Documentar y validar
  - `docs/mcp-tools.md`, README, pruebas de paridad, aislamiento y determinismo; `uv run pytest`, `ruff`, `mypy src`.
  - _Requerimiento: Requirement 2, Requirement 4_
  - _Capa: Docs / QA_
  - _Depende de: 3_

## Notes

- Depende de SPEC-012 (evento canónico) y SPEC-013 (catálogo).
- No se agregan tablas ni migraciones.

## Task Dependency Graph

```json
{
  "waves": [
    {"id": 0, "tasks": ["1"]},
    {"id": 1, "tasks": ["2"]},
    {"id": 2, "tasks": ["3"]},
    {"id": 3, "tasks": ["4"]}
  ]
}
```
