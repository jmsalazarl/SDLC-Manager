# ADR-0017: Orden de validación de clientes

## Estado

Aceptada. Acordada con el mantenedor el 2026-12-08.

## Contexto

Ningún cliente está validado de punta a punta. El mantenedor usa Kiro a diario en
el entorno de trabajo (licencia de la organización, puede instalar el MCP allí),
Codex en proyectos personales y tendrá Claude Code más adelante. El uso diario
genera retroalimentación real más rápido que una prueba aislada.

## Decisión

El orden de validación y de inversión es:

1. **Kiro**, en el entorno de trabajo, como campo de pruebas principal.
2. **Codex**, en proyectos personales.
3. **Claude Code**, cuando exista licencia.
4. **OpenCode**: en pausa (ADR-0016).

Un cliente solo pasa a `VALIDADO EN CLIENTE REAL` tras una sesión real en la que
el agente cite contenido que solo podía venir de SDLC Manager (SPEC-015). La
rebanada de Kiro debe estar en uso diario antes de implementar Codex.

## Consecuencias

- ADR-0006 (independencia de Kiro) se mantiene: Kiro es el primer cliente validado,
  no una dependencia del núcleo.
- El instalador y el exportador de Kiro pasan a ser el primer objetivo.
- La superficie de la herramienta del trabajo es IDE-like (Kiro Crew; D-06 aceptada,
  2026-12-08); la exportación de Kiro se detalla en SPEC-015.
- Hay que probar en el trabajo sin extraer información interna (ADR-0015).

## Alternativas descartadas

- Codex primero: es el cliente de los proyectos personales, pero genera menos uso
  diario.
- Validar los cuatro clientes en paralelo: dispersa el esfuerzo.
