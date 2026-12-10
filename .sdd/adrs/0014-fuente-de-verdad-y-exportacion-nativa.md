# ADR-0014: Fuente de verdad y exportación nativa

## Estado

Aceptada. Coherente con D-03 (catálogo central por ámbito, exportado a cada repositorio), aceptada por Jorge el 2026-12-08.

## Contexto

Cada cliente carga por sí mismo sus propios archivos: en Kiro, `.kiro/steering/`,
`.kiro/skills/` y `.kiro/hooks/*.json` en el workspace, y `~/.kiro/steering/`,
`~/.kiro/skills/` y `~/.kiro/hooks/` en el alcance global; `AGENTS.md`, `.agents/skills/` y
`.codex/hooks.json` en Codex; `CLAUDE.md`, `.claude/rules/` y `.claude/skills/`
en Claude Code. Competir con esas funciones sería frágil y duplicaría trabajo.
Además, `CLAUDE.md` y `AGENTS.md` son contexto, no configuración obligatoria; la
documentación de Claude Code recomienda un hook `PreToolUse` para bloquear.

Observación previa de SPEC-010: un hook real de Kiro produjo la recomendación,
pero no se confirmó que el agente la recibiera.

## Decisión

El catálogo de SDLC Manager es la fuente de verdad. Los archivos de cada cliente
son derivados que genera un exportador aditivo (`sdlc-manager export`), con plan
previo, backup, marcador administrado, huella y retiro selectivo, reutilizando
las primitivas de `IntegrationInstaller`.

Los steerings usan el vocabulario de inclusión de Kiro (`always`, `fileMatch`,
`manual`, `auto`) como formato fuente. Hacia Codex y Claude Code se degradan de
forma documentada.

El bloqueo se aplica únicamente con hooks y gates, nunca con steerings, y solo en
eventos donde el contrato oficial del cliente lo permita y tras una prueba real.

## Consecuencias

- El contexto funciona aunque el MCP no esté conectado.
- El exportador debe informar degradaciones y diferenciar contexto de activación.
- Los archivos exportados no se editan a mano; el estado compara huellas.
- En Kiro hay dos destinos: global `~/.kiro/` (reglas de ámbito: catálogo de la
  organización en la máquina de trabajo, catálogo personal en la máquina propia) y
  workspace `<repo>/.kiro/` (específico del proyecto). Ante instrucciones en
  conflicto, Kiro da prioridad al workspace; los hooks de ambos alcances se
  ejecutan juntos ([steering](https://kiro.dev/docs/steering/),
  [configuración](https://kiro.dev/docs/configuration/)).
- El instalador actual (1.045 líneas) no crece: se extraen primitivas comunes.
- Los hooks de Codex exigen revisión y confianza humana tras cada cambio.

## Alternativas descartadas

- Que el MCP sea el único canal: no cubre sesiones sin conexión ni la carga
  automática.
- Mantener los archivos nativos a mano en cada repositorio: divergencia entre
  clientes y proyectos.
- Un formato fuente propio sin relación con Kiro: más traducciones con pérdida en
  el cliente principal.
