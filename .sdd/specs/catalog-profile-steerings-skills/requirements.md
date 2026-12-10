# Requirements Document

## Introduction

SDLC Manager no tiene el concepto de "este proyecto usa Quarkus, Panache y GitLab CI". Esta spec agrega un **catálogo central por ámbito** con perfiles de stack, steerings y skills en archivos versionables, los valida, los asocia a un proyecto y los expone por MCP: perfil y steerings como recursos, skills como prompts. La composición de contexto es SPEC-014 y la exportación SPEC-015.

## Glosario

- **Catálogo:** directorio con `catalog.yaml`, `profiles/`, `steerings/` y `skills/` de un solo ámbito.
- **Ámbito (realm):** `personal` u `organization`, declarado en `catalog.yaml`.
- **Perfil de stack:** YAML con preferencias tecnológicas estructuradas.
- **Steering:** Markdown con front matter que define una regla y su modo de inclusión (`always`, `fileMatch`, `manual`, `auto`, semántica de Kiro).
- **Skill:** directorio `skills/<name>/SKILL.md` con front matter `name` y `description` (estándar abierto Agent Skills).
- **Vinculación:** relación proyecto ↔ perfil, guardada en `.sdlc-manager/config.json`.

## Requisitos confirmados

### Requirement 1: Perfil de stack

**User Story:** Como desarrollador, quiero declarar el stack de cada proyecto una vez, para que SDLC Manager lo recuerde entre sesiones y clientes.

#### Acceptance Criteria

1. THE Catalog_Loader SHALL cargar perfiles con un esquema Pydantic estricto.
2. WHEN un proyecto está vinculado a un perfil, THE Sdlc_Manager SHALL devolver ese perfil sin leer otros proyectos.
3. THE Stack_Profile SHALL expresar lenguaje, frameworks, construcción, pruebas, CI, nube, preferencias y prácticas a evitar.

### Requirement 2: Steerings seleccionables

#### Acceptance Criteria

1. THE Steering SHALL declarar un modo de inclusión entre `always`, `fileMatch`, `manual` y `auto`; `auto` exige `name` y `description`.
2. WHEN el modo es `fileMatch`, THE Catalog SHALL seleccionarlo solo si algún archivo coincide con `fileMatchPattern`.
3. THE Catalog SHALL servir solo steerings con `status: approved`.

### Requirement 3: Skills en formato estándar

#### Acceptance Criteria

1. THE Catalog SHALL almacenar cada skill como `skills/<name>/SKILL.md` con `name` igual a la carpeta (minúsculas, números y guiones, máximo 64 caracteres) y `description` de hasta 1.024 caracteres.
2. THE Skill_Loader SHALL rechazar skills sin `name` o `description`.
3. THE Sdlc_Manager SHALL NOT ejecutar scripts de un skill; si existe `scripts/` lo marca `has_scripts` y exige aprobación explícita al exportar.
4. THE Exporter SHALL poder copiar el skill sin transformación a las ubicaciones de skills de cada cliente (SPEC-015).

### Requirement 4: Catálogo central por ámbito y aislamiento

#### Acceptance Criteria

1. THE Sdlc_Manager SHALL mantener un catálogo central por ámbito como fuente de verdad, exportado a cada repositorio (D-03, aceptada por Jorge el 2026-12-08).
2. THE Catalog_Loader SHALL exigir `kind` en `catalog.yaml` y, para `organization`, `organization_id`.
3. IF las raíces configuradas tienen distinto `kind` u `organization_id`, THEN THE Sdlc_Manager SHALL rechazar el arranque con `CATALOG_REALM_MIXED`.
4. THE Work_Instance SHALL NOT heredar ni leer el catálogo personal (D-08, aceptada por Jorge el 2026-12-08; ADR 0015).
5. THE Catalog_Loader SHALL rechazar archivos fuera del árbol del catálogo, incluidos enlaces simbólicos que escapen.

## Propuestas

### Requirement 5: Formato de archivos [PROPUESTA]

#### Acceptance Criteria

1. THE Catalog SHALL usar `profiles/<id>.yaml` y `steerings/<id>.md` con front matter YAML.
2. THE Loader SHALL rechazar archivos mayores a 64 KiB, identificadores que no sean `[a-z0-9-]{1,64}` y front matter desconocido, y reportar errores por archivo (código, ruta relativa, campo).
3. THE Steering_Body y el cuerpo del skill SHALL tratarse como texto: no se ejecutan ni se interpolan variables.

### Requirement 6: Recursos y prompts MCP de solo lectura [PROPUESTA]

#### Acceptance Criteria

1. THE Mcp_Server SHALL declarar `resources` y exponer `sdlc://catalog`, `sdlc://profiles/{id}` y `sdlc://steerings/{id}`, como recursos concretos y plantillas.
2. THE Mcp_Server SHALL declarar `prompts` y registrar un prompt por skill aprobado con su `name`, con argumentos de texto opcionales `task` y `files`.
3. WHEN un recurso o prompt no exista o sea de otro ámbito, THE Mcp_Server SHALL devolver el error estándar sin revelar rutas.
4. THE Mcp_Server SHALL NOT exponer borradores ni contenido de otro ámbito.

Los recursos y prompts son superficie secundaria: ver capacidades de clientes en `docs/vision.md`, sección 5.

### Requirement 7: Vinculación de proyecto [PROPUESTA]

#### Acceptance Criteria

1. THE Cli SHALL ofrecer `sdlc-manager catalog validate` y `sdlc-manager catalog bind --project-root . --profile <id>`.
2. THE Binding SHALL guardarse en `.sdlc-manager/config.json` junto a la identidad existente del proyecto.
3. WHEN el perfil no exista en el catálogo activo, THE Cli SHALL rechazar la vinculación.

### Requirement 8: Migración del skill propio [PROPUESTA]

#### Acceptance Criteria

1. THE Repository SHALL agregar el front matter estándar a `.sdd/skills/validacion-sdd/SKILL.md` (hoy empieza con un título, sin front matter) o documentar por qué se mantiene aparte.

## Decisiones pendientes

D-11, D-12, D-13, D-14, D-15 y D-16. Ver `docs/vision.md`, sección 7.

## Fuera De Alcance Inicial

- Exportación a clientes (SPEC-015).
- Edición del catálogo desde herramientas MCP; los cambios se hacen en archivos.
- Contenido real de cualquier organización.
