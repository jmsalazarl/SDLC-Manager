# Diseño de `get_task_context`

## Overview

Un `TaskContextComposer` en la capa de aplicación llama a servicios existentes y al selector de SPEC-013, ordena por prioridad, aplica el presupuesto y devuelve un modelo Pydantic. La herramienta MCP y el comando `context` son adaptadores delgados sobre el mismo compositor.

## Arquitectura

```mermaid
flowchart LR
    T[get_task_context MCP] --> C[TaskContextComposer]
    CLI[sdlc-manager context] --> C
    C --> CAT[Catalog: perfil, steerings, skills]
    C --> R[Reglas y practicas]
    C --> EXP[ExperienceEngine]
    C --> WF[WorkflowService: gates]
    C --> OUT[JSON o texto hook]
```

## Contrato

```text
TaskContextInput: project_id?, phase, files[], event?, task?, include_manual[], max_chars=6000
TaskContext: schema_version, project_id, realm{kind, organization_id?},
  profile, steerings[], rules[], practices[], experiences[], skills[{id, description, prompt}],
  gates[{code, required, checks}], truncated, omitted[], warnings[{code, piece, message}]
```

`gates` lista los gates de la etapa; no los evalúa. Para decidir se usan `evaluate_gate` o `process_sdlc_event`.

## Selección

1. Normalizar el evento con `normalize_event_name` (SPEC-012).
2. Reglas y prácticas: servicios existentes con `{event, stage, changed_files, component, project_id}`.
3. Steerings: `select` de SPEC-013. La coincidencia `auto` compara palabras de `phase` y `task` con `description` y `tags`; es simple y reproducible.
4. Experiencias: `ExperienceEngine.search(...)`, las primeras cinco.
5. Ordenar por prioridad y recortar al presupuesto.

## Presupuestos iniciales

| Superficie | Presupuesto | Fuente |
|---|---|---|
| Herramienta MCP | 6.000 caracteres | Valor propio |
| Hook | 2.400 caracteres | Kiro CLI V3 guarda en archivo la salida mayor a 3.000; Codex usa 2.500 tokens por defecto |

## Componentes y seguridad

- `application/services/task_context.py`: compositor con dependencias inyectadas, sin SDKs de clientes. Si exigiera crecer `SdlcService`, se extrae un servicio nuevo.
- `mcp/server.py`: herramienta; `cli.py`: comando `context` y render `hook`.
- `files` se valida como `affected_files` (relativas, sin `..`) y solo se usa para patrones; no se leen archivos del disco. `task` se limita en longitud. El contenido del catálogo es texto.

## Pruebas

Selección por modo; paridad con `get_applicable_rules` y `get_applicable_practices`; presupuesto y `omitted`; aislamiento entre proyectos y ámbitos; determinismo; protocolo MCP en memoria y CLI por subproceso.

## Riesgos

| Riesgo | Mitigación |
|---|---|
| El agente no llama a la herramienta | Archivos exportados y hooks (SPEC-015). |
| Respuesta demasiado grande | Presupuesto, prioridad, `omitted`. |
| Coincidencia `auto` pobre | Descripciones precisas; ajustar tras la validación. |

## Correctness Properties

1. La respuesta es una función pura del catálogo, SQLite y entrada.
2. Ningún elemento de otro proyecto o ámbito aparece.
3. Un fallo de un motor aparece en `warnings`.
4. La herramienta nunca escribe en SQLite.
5. La salida hook nunca supera su presupuesto.
