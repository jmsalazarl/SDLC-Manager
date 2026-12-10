# Implementation Plan: Exportación nativa y validación por cliente

## Tasks

- [ ] 1. Extraer primitivas del instalador
  - Plan, backup, escritura atómica, marcador y retiro en `infrastructure/export/primitives.py`, sin cambiar el instalador.
  - _Requerimiento: Requirement 1_
  - _Capa: Infraestructura_
  - _Depende de: ninguno_

- [ ] 2. Exportador de Kiro con destinos global y workspace
  - [ ] 2.1 Steerings base con `inclusion: always`, perfil y skills.
  - [ ] 2.2 Destino global `~/.kiro/` y workspace `<repo>/.kiro/`, con vinculación de ámbito y `REALM_MISMATCH`.
  - [ ] 2.3 Hook de inicio de sesión con `context --format hook`; fragmento `resources` para agentes personalizados.
  - [ ] 2.4 Exportar los cuatro modos de inclusión y ofrecer el respaldo `always` compatible con el CLI como opción.
  - _Requerimiento: Requirement 1, Requirement 2, Requirement 3, Requirement 5_
  - _Capa: Infraestructura / Integración_
  - _Depende de: 1_

- [ ] 3. Comandos `export plan|apply|status|remove`
  - _Requerimiento: Requirement 5_
  - _Capa: CLI_
  - _Depende de: 2_

- [ ] 4. Preparar la validación
  - Catálogo de ejemplo con marcas únicas y plantilla de informe.
  - _Requerimiento: Requirement 4, Requirement 6_
  - _Capa: QA / Docs_
  - _Depende de: ninguno_

- [ ] 5. Validar con Kiro en el trabajo
  - Sesión real; matriz a a j; registrar variante, superficie y versión.
  - _Requerimiento: Requirement 3, Requirement 4, Requirement 6_
  - _Capa: QA_
  - _Depende de: 3, 4_

- [ ] 6. Exportador y validación de Codex
  - Bloque en `AGENTS.md`, límite de tamaño, degradaciones, skills y hooks; sesión real.
  - _Requerimiento: Requirement 5, Requirement 6_
  - _Capa: Integración / QA_
  - _Depende de: 5_

- [ ] 7. Exportador de Claude Code
  - Marcado `NOT_VERIFIED`; validar cuando exista licencia.
  - _Requerimiento: Requirement 5_
  - _Capa: Integración_
  - _Depende de: 5_

- [ ] 8. Pruebas y documentación
  - Aislamiento, idempotencia, regresión del instalador; README de integraciones y matriz de capacidades.
  - _Requerimiento: Requirement 1, Requirement 2, Requirement 4_
  - _Capa: QA / Docs_
  - _Depende de: 6, 7_

## Notes

- D-03 y D-08 están aceptadas. D-06 está aceptada: IDE-like (Kiro Crew).
- OpenCode no se toca.
- No se escribe en alcance de usuario de Codex o Claude Code.

## Task Dependency Graph

```json
{
  "waves": [
    {"id": 0, "tasks": ["1", "4"]},
    {"id": 1, "tasks": ["2"]},
    {"id": 2, "tasks": ["3"]},
    {"id": 3, "tasks": ["5"]},
    {"id": 4, "tasks": ["6", "7"]},
    {"id": 5, "tasks": ["8"]}
  ]
}
```
