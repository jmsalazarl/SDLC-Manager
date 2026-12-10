# Implementation Plan: Catálogo de perfil, steerings y skills

## Tasks

- [ ] 1. Modelos de dominio y esquemas
  - `StackProfile`, `Steering`, `Skill`, `Realm`, `InclusionMode` con Pydantic estricto.
  - _Requerimiento: Requirement 1, Requirement 2, Requirement 3_
  - _Capa: Dominio_
  - _Depende de: ninguno_

- [ ] 2. Cargador y validación del catálogo
  - `catalog.yaml`, perfiles, steerings y skills; límites; errores por archivo; protección contra salidas de la raíz; `CATALOG_REALM_MIXED`.
  - _Requerimiento: Requirement 4, Requirement 5_
  - _Capa: Infraestructura / Seguridad_
  - _Depende de: 1_

- [ ] 3. Selector de steerings
  - Función pura con los cuatro modos y filtros `applies_to`.
  - _Requerimiento: Requirement 2_
  - _Capa: Aplicación_
  - _Depende de: 1_

- [ ] 4. Recursos, plantillas y prompts MCP
  - `sdlc://catalog`, `sdlc://profiles/{id}`, `sdlc://steerings/{id}` y un prompt por skill, con pruebas de protocolo.
  - _Requerimiento: Requirement 6_
  - _Capa: MCP_
  - _Depende de: 2_

- [ ] 5. CLI `catalog validate` y `catalog bind`
  - _Requerimiento: Requirement 7_
  - _Capa: CLI_
  - _Depende de: 2_

- [ ] 6. Catálogo de ejemplo y documentación
  - `knowledge/catalog-demo/` ficticio; front matter en `.sdd/skills/validacion-sdd`; `docs/mcp-tools.md`.
  - _Requerimiento: Requirement 5, Requirement 8_
  - _Capa: Docs_
  - _Depende de: 4, 5_

- [ ] 7. Validar
  - `uv run pytest`, `ruff`, `mypy src`; pruebas de aislamiento y protocolo.
  - _Requerimiento: Requirement 4, Requirement 6_
  - _Capa: QA_
  - _Depende de: 3, 6_

## Notes

- D-03 y D-08 están aceptadas (`docs/vision.md`, sección 7).
- No se cambia el esquema SQLite ni se agregan herramientas MCP.

## Task Dependency Graph

```json
{
  "waves": [
    {"id": 0, "tasks": ["1"]},
    {"id": 1, "tasks": ["2", "3"]},
    {"id": 2, "tasks": ["4", "5"]},
    {"id": 3, "tasks": ["6"]},
    {"id": 4, "tasks": ["7"]}
  ]
}
```
