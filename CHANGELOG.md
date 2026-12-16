# Registro de cambios

## Sin publicar

### Añadido

- Medición del contexto de Codex, comparación con la base de cada PR,
  actualizaciones semanales de acciones y cancelación de CI obsoleta del mismo PR.

- Validación automática de los documentos, perfiles, bloque compacto de Codex
  y paquetes offline de PAIS mediante pruebas locales y GitHub Actions.

### Cambiado

- La skill evita duplicar la coordinación del proyecto y reutiliza solo
  evidencia vigente sin omitir aprobaciones.

- El adaptador de Codex ofrece un bloque global compacto. La skill `pais`
  reutiliza las reglas vigentes de la sesión y consulta solo las referencias
  necesarias para cada tarea.

## v0.1.0 — 2026-11-26

### Añadido

- Principios de razonamiento, toma de decisiones y ejecución en `CORE.md`.
- Reglas de idioma y redacción en `LANGUAGE.md` y `WRITING.md`.
- Proceso de retroalimentación y aprobación de preferencias en `FEEDBACK.md`.
- Punto de entrada `BOOTSTRAP.md` con carga selectiva de contexto y descubrimiento de proyectos.
- Catálogo de proyectos con perfiles para CodeConductor y MicroSDD.
- Política de versionado y procedimiento de publicación en el README.
- Adaptadores para ChatGPT, Claude, Claude Code, Codex, Gemini, Cursor, Muse Code y OpenCode, con verificación de acceso local y remoto.
- Adaptador para Google Antigravity y skill portable de PAIS con referencias locales.
- Guía de calibración con escenarios reproducibles y medición del contexto adicional de PAIS.

### Cambiado

- Adaptadores auditados contra la documentación oficial. Gemini Apps usa Skills y cada plataforma documenta su mecanismo de instrucciones globales.
- La plantilla de reglas de proyecto admite proyectos con distintas convenciones.
- El README describe la arquitectura y explica cómo usar PAIS con instrucciones globales y una copia local.
