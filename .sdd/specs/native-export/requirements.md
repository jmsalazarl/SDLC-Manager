# Requirements Document

## Introduction

El catálogo central (SPEC-013) es la fuente de verdad, pero cada cliente carga por sí mismo sus archivos: steerings, `AGENTS.md`, skills y hooks. Esta spec define el exportador que traduce el catálogo a esos formatos y el protocolo para validar cada cliente con una sesión real. Kiro primero, Codex después, Claude Code cuando exista licencia. OpenCode está en pausa.

El exportador reutiliza los principios de `IntegrationInstaller` (plan, backup, marcador administrado, retiro selectivo) y no reemplaza a `sdlc-manager init` ni a `integrations`. Las capacidades de cada cliente y sus fuentes están en [`docs/vision.md`](../../../docs/vision.md), sección 5.

## Glosario

- **Destino global:** `~/.kiro/` (reglas de ámbito) en la máquina del mantenedor.
- **Destino workspace:** `<repo>/.kiro/` (específico del proyecto).
- **Archivo administrado:** archivo o bloque con el marcador `sdlc-manager-managed`, actualizable y retirable.
- **Degradación:** mapeo con pérdida de una capacidad que el cliente no soporta.
- **Validación de punta a punta:** sesión real en la que el agente cita contenido que solo podía venir de SDLC Manager.

## Requisitos confirmados

### Requirement 1: Exportación aditiva y reversible

#### Acceptance Criteria

1. WHEN se solicita una exportación, THE Exporter SHALL mostrar primero un plan con los archivos a crear, modificar o conservar.
2. THE Exporter SHALL conservar contenido ajeno: escribe solo archivos nuevos con marcador o bloques delimitados dentro de `AGENTS.md` o `CLAUDE.md`.
3. IF un archivo existente no administrado coincide con el destino, THEN THE Exporter SHALL rechazarlo como conflicto.
4. THE Exporter SHALL crear backups antes de modificar y retirar solo lo administrado.

### Requirement 2: Separación de ámbitos y dos destinos en Kiro

#### Acceptance Criteria

1. THE Sdlc_Manager SHALL mantener un catálogo central por ámbito, exportado a cada repositorio (D-03, aceptada por Jorge el 2026-12-08).
2. THE Exporter SHALL soportar dos destinos en Kiro: global `~/.kiro/` para reglas de ámbito y workspace `<repo>/.kiro/` para lo específico del proyecto.
3. WHEN el destino global esté en la máquina de trabajo, THE Exporter SHALL escribir solo contenido del catálogo de la organización; en la máquina personal, solo del catálogo personal.
4. THE Work_Instance SHALL NOT heredar preferencias personales (D-08, aceptada por Jorge el 2026-12-08; ADR 0015).
5. WHEN el destino esté vinculado a un ámbito distinto del de la instancia, THE Exporter SHALL rechazar la exportación con `REALM_MISMATCH`.
6. THE Exported_Files SHALL registrar el ámbito y el id del catálogo de origen, sin rutas absolutas.

### Requirement 3: Kiro con superficie IDE-like

#### Acceptance Criteria

1. THE Exporter SHALL exportar steerings de Kiro con los cuatro modos de inclusión (`always`, `fileMatch`, `manual`, `auto`), porque la herramienta del trabajo es IDE-like (D-06 aceptada: IDE-like, Kiro Crew).
2. THE Exporter SHALL ofrecer como opción el respaldo compatible con el CLI, que exporta los steerings críticos con `inclusion: always`.
3. THE Export_Report SHALL recordar que los agentes personalizados necesitan `resources` (`file://` y `skill://`) para cargar steerings y skills.
4. THE Spec SHALL registrar como supuesto a verificar que el gateway de la organización solo afecta el enrutamiento del modelo y no los formatos de archivos `.kiro/`.

### Requirement 4: Honestidad de capacidad

#### Acceptance Criteria

1. THE Export_Report SHALL clasificar cada archivo como contexto (steering, skill, `AGENTS.md`) o activación (hook).
2. THE Exporter SHALL NOT presentar los steerings como bloqueo; solo hooks y gates pueden detener una acción, y solo si el contrato oficial del cliente lo permite.
3. THE Validation_Report SHALL marcar `VALIDADO EN CLIENTE REAL` solo tras una sesión real en la que el agente cite contenido que solo podía venir de SDLC Manager.
4. THE Validation SHALL usar un proyecto temporal ficticio y evidencia sin código, nombres, rutas ni datos internos de la organización.

## Propuestas

### Requirement 5: Mapeo por cliente [PROPUESTA]

#### Acceptance Criteria

1. THE Exporter SHALL escribir para Kiro steerings en `steering/`, skills en `skills/` y hooks `hooks/sdlc-manager-*.json` (`version: "v1"`) dentro del destino global o workspace.
2. THE Exporter SHALL escribir para Codex un bloque administrado en `AGENTS.md`, skills en `.agents/skills/` y hooks en `.codex/hooks.json`, respetando el límite combinado de 32 KiB e informando que cada hook se confía por huella.
3. THE Exporter SHALL escribir para Claude Code `CLAUDE.md` o `AGENTS.md`, reglas en `.claude/rules/` con `paths:` y skills en `.claude/skills/`, marcado `NOT_VERIFIED` hasta una sesión real.
4. THE Cli SHALL ofrecer `sdlc-manager export plan|apply|status|remove <cliente> --target global|workspace` con `--dry-run`, y detectar archivos desactualizados por huella.

### Requirement 6: Validación por cliente [PROPUESTA]

#### Acceptance Criteria

1. THE Validation_Plan SHALL comprobar por cliente: (a) el MCP conecta y lista herramientas; (b) los recursos y prompts aparecen donde el cliente los soporta; (c) el steering `always` se carga; (d) el steering `fileMatch` se incluye solo al tocar un archivo que coincide; (e) el hook de inicio de sesión o de prompt entrega contexto visible; (f) el agente llama a `get_task_context`; (g) un skill exportado se activa; (h) el ámbito no se mezcla; (i) el retiro restaura el estado previo; (j) el destino global y el de workspace se cargan y, en conflicto, prevalece el workspace.
2. THE Validation_Plan SHALL registrar la variante y la versión de Kiro Crew.
3. THE Validation_Report SHALL guardarse en `.sdd/audit/<fecha>-<cliente>-e2e.md` y actualizar `docs/framework-architecture-audit.md` y `integrations/<cliente>/README.md`.
4. THE Validation_Plan SHALL cerrar las brechas de SPEC-010: visibilidad de la salida de hooks en Kiro, recursos concretos frente a plantillas y soporte de prompts MCP en Codex.

## Decisiones pendientes

D-07 (cierre de SPEC-010), D-20, D-21, D-22, D-23 y D-24. Ver `docs/vision.md`, sección 7.

## Fuera De Alcance Inicial

- Exportación a OpenCode (en pausa).
- Enforcement por defecto.
- Escribir en alcance de usuario de Codex o Claude Code.
