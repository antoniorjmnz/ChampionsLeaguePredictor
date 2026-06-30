# Webapp TFG

Esta carpeta contiene la nueva versión de la web del TFG, montada sobre una base moderna con `npm`, `Vite` y `React`.

## Objetivo

Tomar la web estática de `webapp_resultados` como borrador funcional y convertirla en una base más profesional, modular y fácil de mantener.

## Estado actual

- Estructura modular creada desde cero.
- Datos copiados a `public/`.
- Pestañas principales migradas:
  - clasificación global
  - estudio académico HPC
  - simulaciones de caso extremo
  - consulta de simulaciones
  - metodología
- Dependencias instaladas.
- Compilación validada con `npm run build`.

## Comandos

```bash
npm install
npm run dev
npm run build
```

## Carpeta de referencia

La carpeta `webapp_resultados` sigue existiendo como borrador/versión estática de referencia.

La carpeta `webapp_tfg` es la nueva base sobre la que conviene seguir trabajando a partir de ahora.

## Relación con la documentación del TFG

La documentación funcional y técnica de esta web debe reutilizarse en:

- **Anexo II**: análisis funcional, actores, requisitos, casos de uso y plan de pruebas.
- **Anexo III**: arquitectura, componentes, carga de datos, construcción y diseño de implantación.

Como apoyo, se han generado documentos base en:

- `02_MEMORIA_Y_DOCS/Documentacion/02_DOCUMENTOS_TFG/BASE_ANEXO_II_WEBAPP_TFG.md`
- `02_MEMORIA_Y_DOCS/Documentacion/02_DOCUMENTOS_TFG/BASE_ANEXO_III_WEBAPP_TFG.md`

## Siguiente paso recomendado

1. Revisar visualmente la nueva app con `npm run dev`.
2. Igualar o mejorar los últimos detalles de estilo respecto al borrador estático.
3. Seguir corrigiendo textos, tildes y coherencia de datos ya directamente sobre esta versión React.
