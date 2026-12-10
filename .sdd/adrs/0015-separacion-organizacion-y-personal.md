# ADR-0015: Separación estricta de ámbitos organización y personal

## Estado

Aceptada (D-08). Acordada con el mantenedor el 2026-12-08.

## Contexto

El mantenedor usa SDLC Manager en un entorno de trabajo con licencias y políticas
de una organización, y en proyectos personales con licencias propias. El
contenido de un mundo no debe llegar al otro. El roadmap ya prevé paquetes por
organización (V3) y las prácticas tienen `scope` `ORGANIZATION` con
`organization_id`.

## Decisión

- Cada catálogo declara su ámbito (`kind`: `personal` u `organization`, y
  `organization_id` para el segundo).
- Una instancia de SDLC Manager (proceso, base SQLite y exportaciones) pertenece
  a un solo ámbito. Mezclar raíces de distinto ámbito impide el arranque
  (`CATALOG_REALM_MIXED`).
- El exportador rechaza escribir contenido de un ámbito en un proyecto vinculado a
  otro (`REALM_MISMATCH`).
- Este repositorio no contiene contenido, código ni información interna de
  ninguna organización: ni en specs, ni en ADR, ni en pruebas, ni en catálogos de
  ejemplo. Los ejemplos son ficticios y genéricos.
- La instancia de trabajo no hereda preferencias personales por defecto.

## Consecuencias

- Hay catálogos y bases de datos separados por ámbito.
- Los catálogos de la organización viven solo donde la organización lo permite y
  no se sincronizan con servicios personales.
- La evidencia de validación obtenida en el trabajo se sanitiza antes de entrar
  al repositorio.
- Compartir una preferencia entre ámbitos exige copiarla de forma explícita.

## Alternativas descartadas

- Un catálogo único con etiquetas de ámbito: un error de configuración mezclaría
  datos.
- Una instancia con varios ámbitos y filtros: aumenta la superficie de fuga.
- Herencia automática de preferencias personales hacia el trabajo: contradice la
  separación.
