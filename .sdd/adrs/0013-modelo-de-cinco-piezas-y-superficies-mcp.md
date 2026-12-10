# ADR-0013: Modelo de cinco piezas y superficies MCP

## Estado

Aceptada. Jorge aprobó la recomendación de reducir redundancia y ordenar el SDD el 2026-12-08; el modelo de cinco piezas es la base de esa organización.

## Contexto

SDLC Manager expone 21 herramientas y ningún recurso ni prompt. Sus reglas son
de gobernanza; no existe el concepto de perfil de stack. El objetivo acordado el
2026-12-08 es una fuente de verdad que conduzca el SDLC y recuerde preferencias,
steerings, skills y hooks.

Las capacidades reales de los clientes (verificadas el 2026-12-08, ver
`docs/vision.md`, sección 5) son desiguales: las herramientas MCP las consumen
Kiro, Codex y Claude Code; los prompts los consume Kiro desde el menú `#` pero no
Codex (según fuentes de terceros, sin confirmación oficial); los recursos en
Kiro los elige la persona y en Codex solo los lee el modelo.

## Decisión

Se adopta un modelo de cinco piezas y se asigna a cada pieza una superficie:

| Pieza | Existente que se reutiliza | Superficie |
|---|---|---|
| Perfil de stack | Nuevo (catálogo) | Recurso MCP, archivo exportado y sección de `get_task_context` |
| Steerings | Prácticas aprobadas como recomendaciones contextuales | Recurso MCP, archivo exportado y sección de `get_task_context` |
| Skills | `.sdd/skills` como origen de formato | Prompt MCP y archivo `SKILL.md` exportado |
| Hooks | Adaptadores y `SdlcEventProcessor` | Archivos de hooks exportados |
| Gates | `PolicyEngine`, workflow y evidencias | Herramientas existentes; lista en `get_task_context` |

La herramienta `get_task_context` es la vía común a todos los clientes. Los
recursos y prompts se ofrecen como superficie secundaria y nunca como único
canal.

## Consecuencias

- Los motores existentes no se reescriben; se mapean sobre el modelo.
- Un contenido nuevo debe encajar en una de las cinco piezas o justificarse en
  otro ADR.
- El servidor declara las capacidades `resources` y `prompts` además de `tools`.
- La carga automática de contexto depende de archivos exportados y de hooks, no
  de recursos ni prompts.
- Hay que validar en Kiro cómo muestra recursos concretos y plantillas
  (`NOT_VERIFIED` hasta SPEC-015).

## Alternativas descartadas

- Solo herramientas MCP: no entregan contexto sin que el agente decida llamarlas
  y no cubren Kiro sin conexión.
- Skills solo como prompts MCP: Codex no los consume.
- Almacenar perfil y steerings en SQLite: se pierde revisión en Git y exportación
  directa.
