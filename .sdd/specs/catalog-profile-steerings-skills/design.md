# Diseño del catálogo: perfil, steerings y skills

## Overview

Un `CatalogLoader` lee un catálogo de archivos, lo valida con Pydantic y lo entrega como modelos inmutables. El servidor MCP lo expone como recursos y prompts de solo lectura; `get_task_context` (SPEC-014) y el exportador (SPEC-015) lo consumen. SQLite no cambia.

## Estructura

```text
<raíz-del-catálogo>/            # catálogo central por ámbito (D-03)
  catalog.yaml                  # id, kind (personal|organization), organization_id?, version
  profiles/<id>.yaml
  steerings/<id>.md
  skills/<name>/SKILL.md        # + references/, assets/, scripts/ opcionales
```

Configuración: `SDLC_MANAGER_CATALOG_PATHS` (lista, igual que `SDLC_MANAGER_POLICY_PATHS`).

### Ejemplos ficticios

```yaml
# profiles/java-quarkus-gitlab.yaml
id: java-quarkus-gitlab
name: Backend Java con Quarkus
version: "1.0.0"
status: approved
language: { name: java, version: "21" }
frameworks: [quarkus, hibernate-orm-panache]
build: maven
testing: [junit5, testcontainers]
ci: gitlab-ci
cloud: aws
preferences: [Preferir inyección por constructor.]
avoid: [Evitar inyección por campo.]
```

```markdown
---
id: quarkus-rest-conventions
title: Convenciones REST con Quarkus
version: "1.0.0"
status: approved
inclusion: fileMatch
fileMatchPattern: ["**/*Resource.java"]
applies_to: { profiles: [java-quarkus-gitlab], phases: [development] }
tags: [rest, quarkus]
---
Cuerpo en Markdown.
```

Un skill usa solo el front matter estándar (`name`, `description`); no se agregan campos propios para que se copie tal cual. `applies_to` es un filtro propio de SDLC Manager; si falta, aplica a cualquier perfil y fase.

## Aislamiento

- `catalog.yaml` es obligatorio. Todas las raíces de una instancia deben coincidir en `kind` y `organization_id`; si no, `CATALOG_REALM_MIXED`.
- Cada ámbito usa su propia base SQLite (`SDLC_MANAGER_DATABASE_URL`).
- La instancia de trabajo no lee el catálogo personal (D-08).
- Las pruebas usan solo contenido ficticio.

## Superficies MCP

| URI o nombre | Contenido | Tipo |
|---|---|---|
| `sdlc://catalog` | Índice del ámbito: perfiles, steerings y skills | Recurso |
| `sdlc://profiles/{id}`, `sdlc://steerings/{id}` | Perfil o steering serializado | Plantilla y recursos concretos |
| Prompt `<name>` | Cuerpo del skill y, si llegan, `task` y `files` | Prompt |

En `MCPServer` (SDK 2.3.0): `@server.resource(uri)` acepta plantillas y `ResourceSecurity` (rechaza recorridos de ruta). Como el número de skills depende del catálogo, los prompts se registran al arrancar con `server.add_prompt(...)`.

## Componentes

| Componente | Responsabilidad |
|---|---|
| `domain/catalog.py` | `StackProfile`, `Steering`, `Skill`, `Realm`, `InclusionMode` |
| `infrastructure/catalog/loader.py` | Lectura, validación, límites, ámbito |
| `infrastructure/catalog/matcher.py` | `select(steerings, context)`: función pura con `fileMatch`, `auto`, `manual` y `applies_to`, reutilizada por SPEC-014 |
| `mcp/resources.py`, `mcp/prompts.py` | Recursos, plantillas y prompts |
| `cli.py` | `catalog validate`, `catalog bind` |

## Pruebas

- Validación: front matter inválido, `auto` sin `description`, identificador inválido, archivo grande, skill sin `name`.
- Aislamiento: mezcla de ámbitos, enlace simbólico fuera de la raíz, recurso de otro ámbito.
- Selección: cada modo de inclusión, borrador excluido.
- Protocolo: `resources/list`, `resources/read`, `prompts/list` y `prompts/get` por MCP en memoria.

## Riesgos

| Riesgo | Mitigación |
|---|---|
| Kiro documenta plantillas de recursos; no está claro si lista recursos concretos | Validarlo en SPEC-015. |
| Soporte de prompts de Codex sin confirmar | Los skills viajan como archivos (SPEC-015). |
| Glob de Kiro distinto del de Python | Probar contra los ejemplos oficiales. |

## Correctness Properties

1. Un catálogo con ámbitos mezclados nunca arranca.
2. Un steering o skill `draft` o `rejected` nunca se sirve.
3. Ningún script de skill se ejecuta dentro del servidor.
4. Ningún recurso revela rutas del sistema de archivos.
