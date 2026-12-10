# ADR-0016: OpenCode en pausa

## Estado

Aceptada. Acordada con el mantenedor el 2026-12-08.

## Contexto

SDLC Manager incluye una integración con OpenCode (plugin, MCP e instrucciones)
que nunca se probó en un cliente real (`NOT TESTED` en
`docs/framework-architecture-audit.md`). El mantenedor observa que OpenCode ha
perdido tracción frente a Kiro (SDD, memoria persistente) y no lo usa en su flujo.
Hay recursos limitados para validar clientes.

## Decisión

La integración con OpenCode queda **en pausa**: se conserva el código, la
documentación y las pruebas existentes, y no se amplían ni se retiran. No se
incluye en el exportador, en el protocolo de validación ni en el roadmap
inmediato. Su estado sigue siendo `NOT TESTED`.

Se reactiva con una decisión explícita y un ADR nuevo.

## Consecuencias

- El mantenimiento se concentra en Kiro, Codex y Claude Code.
- El código de OpenCode puede quedar desactualizado respecto al SDK; no se
  garantiza compatibilidad.
- No se promete soporte de OpenCode en la documentación pública.

## Alternativas descartadas

- Eliminar la integración: se pierde trabajo y se puede necesitar más adelante.
- Seguir ampliándola: valida cuatro proveedores antes de cerrar uno de punta a
  punta.
