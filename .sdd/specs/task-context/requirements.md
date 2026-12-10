# Requirements Document

## Introduction

Hoy un agente debe llamar a `get_sdlc_workflow`, `get_applicable_rules`, `get_applicable_practices` y `search_experiences` por separado y sin perfil de stack. Esta spec agrega la herramienta `get_task_context`, que compone en una sola respuesta determinista el perfil, los steerings, las reglas, las prácticas, las experiencias, los skills y los gates que aplican a una tarea, y su equivalente por CLI para los hooks. Es de solo lectura: no evalúa gates ni registra evidencias.

## Requisitos confirmados

### Requirement 1: Una sola llamada

**User Story:** Como agente, quiero una sola llamada con lo que aplica a mi tarea, para no recorrer varias herramientas.

#### Acceptance Criteria

1. WHEN se invoca `get_task_context` con proyecto, fase y archivos, THE Sdlc_Manager SHALL devolver el perfil, los steerings, las reglas, las prácticas, las experiencias, los skills y los gates aplicables.
2. THE Sdlc_Manager SHALL reutilizar los motores existentes y el selector de SPEC-013, sin duplicar condiciones.
3. THE Tool SHALL ser de solo lectura.

### Requirement 2: Determinismo y aislamiento

#### Acceptance Criteria

1. THE Sdlc_Manager SHALL devolver la misma respuesta para el mismo catálogo, SQLite y entrada.
2. THE Sdlc_Manager SHALL limitar los datos al proyecto y al ámbito de la instancia.
3. IF falla el catálogo o un motor, THEN THE Sdlc_Manager SHALL registrarlo como advertencia o error explícito y SHALL NOT presentarlo como "sin reglas".

## Propuestas

### Requirement 3: Contrato [PROPUESTA]

#### Acceptance Criteria

1. THE Input SHALL aceptar `project_id` (opcional si se resuelve desde `project_root`), `phase` (obligatoria), `files` (hasta 200 rutas relativas validadas), `event`, `task` (hasta 2.000 caracteres), `include_manual` y `max_chars` (por defecto 6.000, máximo 20.000).
2. THE Output SHALL incluir `schema_version`, `project_id`, `realm`, `profile`, `steerings`, `rules`, `practices`, `experiences`, `skills`, `gates`, `truncated`, `omitted` y `warnings`, con el origen de cada elemento (`catalog_id`, `version`, `matched_by`).

### Requirement 4: Selección y presupuesto [PROPUESTA]

#### Acceptance Criteria

1. THE Selector SHALL incluir steerings `always`, los `fileMatch` que coincidan, los `auto` cuyos términos coincidan con `phase` o `task`, y los `manual` listados en `include_manual`; y aplicar `applies_to`.
2. THE Sdlc_Manager SHALL NOT invocar un modelo de lenguaje para elegir contenido.
3. WHEN la respuesta supere `max_chars`, THE Composer SHALL omitir elementos por prioridad inversa y listarlos en `omitted`. La prioridad es: reglas `BLOCK` y gates, perfil, steerings `always`, `fileMatch`, prácticas, `auto`, experiencias, skills.
4. THE Formato_Hook SHALL usar 2.400 caracteres por defecto, por debajo del límite de 3.000 de Kiro CLI V3.

### Requirement 5: CLI para hooks [PROPUESTA]

#### Acceptance Criteria

1. THE Cli SHALL ofrecer `sdlc-manager context --project-root . --phase <fase> [--file <ruta>]... --format json|hook` con el mismo compositor y errores que la herramienta MCP.

## Decisiones pendientes

D-17, D-18 y D-19. Ver `docs/vision.md`, sección 7.

## Fuera De Alcance Inicial

- Evaluar gates o registrar evidencias desde esta herramienta.
- Selección semántica con LLM; almacenar el contexto generado.
