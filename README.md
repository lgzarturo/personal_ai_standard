# Personal AI Standard

Personal AI Standard (**PAIS**) es un estándar personal de trabajo
asistido por inteligencia artificial. Actúa como intermediario agnóstico de
tus preferencias de comunicación, razonamiento e idioma entre tú y cualquier
agente o arnés: si el agente tiene dudas relevantes, pregunta antes de actuar
para clarificar el plan de acción.

## Arquitectura

PAIS reúne preferencias personales en documentos Markdown que cada agente
puede consultar según la tarea. Puede utilizarse de forma independiente de
CodeConductor y MicroSDD.

| Documento | Cuándo consultarlo |
| --- | --- |
| [BOOTSTRAP.md](BOOTSTRAP.md) | Al iniciar una sesión. Indica qué contexto cargar y cómo resolver conflictos. |
| [CORE.md](CORE.md) | En toda sesión. Define los principios de razonamiento, decisión y ejecución. |
| [LANGUAGE.md](LANGUAGE.md) | Para determinar el idioma de la interacción y de cada entregable. |
| [WRITING.md](WRITING.md) | Para tareas de comunicación, redacción o documentación. |
| [FEEDBACK.md](FEEDBACK.md) | Para evaluar el estándar o proponer cambios de preferencias. |
| [Catálogo de proyectos](projects/README.md) | Para identificar los proyectos relevantes y localizar sus perfiles. |
| [Plantilla de reglas](templates/PROJECT_RULES.md) | Al registrar un proyecto en el catálogo. |

Cada perfil reúne las convenciones del proyecto y apunta a sus fuentes de verdad.
El repositorio del proyecto conserva la autoridad sobre la implementación, los
contratos y las verificaciones vigentes. Las herramientas de cada proyecto
aplican sus propios controles de ejecución.

El agente identifica el proyecto mediante la indicación del usuario, el
repositorio Git activo o el contexto inequívoco de la tarea, en ese orden.
Después consulta el catálogo y carga solo los perfiles relevantes. Si el
proyecto carece de perfil, aplica PAIS junto con las convenciones locales
disponibles.

## Activar PAIS directo desde cualquier agente

Si el agente tiene acceso a terminal y archivos locales, puedes pedirle que
instale y active PAIS de forma global copiando esta instrucción (sustituye
`AGENTE` por `detected`, `all` o el nombre de tu arnés):

```text
Instala y activa Personal AI Standard (PAIS) de forma global como intermediario
de mis preferencias de comunicación. Si no existe ~/.pais, clona
https://github.com/lgzarturo/personal_ai_standard.git en "$HOME/.pais"
(en Windows 11 PowerShell: "$HOME\.pais"). Ejecuta scripts/install.py --status
(con python3 en macOS/Linux Fedora, o py/python en Windows 11) y luego
--agent AGENTE --dry-run para mostrarme qué archivos se van a crear o
actualizar. Espera mi confirmación antes de aplicar cambios reales. Cuando
esté instalado, lee BOOTSTRAP.md desde esa copia y pregunta antes de actuar
si tienes dudas relevantes para clarificar el plan.
```

Para agentes web sin terminal ni sistema de archivos, usa la
[instrucción base permanente](adapters/README.md#instrucción-base-permanente)
o la [referencia remota](adapters/README.md#instrucción-para-acceso-remoto)
junto con la skill offline exportada por `adapters/package-skill.py`.

## Instrucción global portable

Añade la [instrucción base permanente](adapters/README.md#instrucción-base-permanente)
al ajuste de usuario que documenta tu adaptador. Para disponer de los documentos
detallados en un agente web, instala la skill de PAIS o adjunta las fuentes
que requiera la tarea. La [referencia remota](adapters/README.md#instrucción-para-acceso-remoto)
está disponible para sesiones con acceso a GitHub.

## Integración con agentes locales

1. Clona el repositorio en una ruta accesible para el agente. Puedes usar
   una sola copia por equipo.

   - **macOS y Linux Fedora (bash/zsh):**

     ```sh
     git clone https://github.com/lgzarturo/personal_ai_standard.git "$HOME/.pais"
     python3 "$HOME/.pais/scripts/install.py" --status
     python3 "$HOME/.pais/scripts/install.py" --agent detected --dry-run
     python3 "$HOME/.pais/scripts/install.py" --agent detected
     ```

   - **Windows 11 (PowerShell):**

     ```powershell
     git clone https://github.com/lgzarturo/personal_ai_standard.git "$HOME\.pais"
     py "$HOME\.pais\scripts\install.py" --status
     py "$HOME\.pais\scripts\install.py" --agent detected --dry-run
     py "$HOME\.pais\scripts\install.py" --agent detected
     ```

     Si prefieres usar `python` en lugar del lanzador `py`, ambos funcionan
     igual. El instalador usa solo la biblioteca estándar de Python 3.9+,
     normaliza la ruta de PAIS con barras `/` y actualiza un bloque gestionado
     sin borrar tus otras reglas.

2. Si prefieres configurar un agente de forma manual, añade la instrucción base
   y el [bloque de copia local](adapters/README.md#instrucción-para-una-copia-local)
   donde indique tu adaptador. En Codex puedes usar la
   [versión compacta](adapters/codex.md#contexto-global-compacto) y consultar
   las reglas especializadas con `$pais` cuando corresponda.
   En Cursor y Muse Code el instalador indica el paso manual pendiente para
   la interfaz o la CLI propia.
3. Conserva el catálogo y los perfiles dentro de `projects/` para que el
   agente pueda seguir los enlaces desde el catálogo. Al actualizar la copia
   con `git pull`, vuelve a ejecutar `scripts/install.py --agent detected`
   para sincronizar la skill offline y las reglas desde una misma revisión.

## Adaptadores

Consulta la [guía de adaptadores](adapters/README.md) para configurar las
instrucciones globales de tu agente e instalar la skill de PAIS con sus
referencias locales.

## Calibración

Consulta los [escenarios de calibración](calibration/README.md) para evaluar
la selección de idioma, el descubrimiento de proyectos, la precedencia de
instrucciones y el consumo de contexto.

## Validación local

Ejecuta `python -B -m unittest discover -s tests -v` desde la raíz con Python 3.12.
La suite usa la biblioteca estándar y no necesita red. El check `validate-pais`
ejecuta el mismo comando en cada pull request y al actualizar `main`.

Comprueba los enlaces locales y sus secciones en Markdown, las referencias
del arranque, el catálogo de perfiles, las rutas personales y los dos ZIP
offline de la skill. El bloque compacto del adaptador Codex ocupa 608 bytes
en UTF-8 con saltos LF. El límite de 640 bytes permite ajustes breves y
se mide antes de sustituir la ruta local.

## Presupuesto de contexto

En un entorno virtual con Python 3.12, ejecuta desde la raíz lo siguiente.

```sh
python -m pip install --only-binary=:all: tiktoken==0.13.0
python scripts/context_budget.py
```

La medición usa `o200k_base` y saltos LF. La primera ejecución puede descargar
el vocabulario. Para medir también el archivo global, añade
`--global-file RUTA_A_AGENTS_MD`. El script cuenta los tokens localmente y solo
imprime cantidades. La CI mide el bloque del adaptador en un entorno aislado.
La skill y la suite estándar siguen funcionando sin instalar el contador.

El bloque admite hasta 200 tokens y 640 bytes. El archivo global admite
1200 tokens. En cada PR se compara el bloque con el SHA de la rama base.
Para reproducir la comparación, añade `--base SHA_COMPLETO`. Si el aumento
supera el 10 %, explica el motivo en una línea nueva de la sección
**Sin publicar** de `CHANGELOG.md` con el prefijo `- Context-budget:`
y al menos cuatro palabras y veinte caracteres alfanuméricos. El revisor
evalúa el motivo. Los límites absolutos se mantienen.

La CI cancela solo ejecuciones anteriores del mismo PR y conserva el límite
de cinco minutos. Dependabot revisa las acciones de GitHub semanalmente.

## Versionado

Las etiquetas de Git con formato `vMAJOR.MINOR.PATCH` identifican las versiones
publicadas del estándar. Consulta [CHANGELOG.md](CHANGELOG.md) para conocer los
cambios incluidos en cada versión. Los números en los documentos Markdown
identifican sus revisiones y la etiqueta de Git identifica la publicación
del conjunto.

| Incremento | Cuándo aplicarlo |
| --- | --- |
| `MAJOR` | A partir de `v1.0.0`, para cambios incompatibles en las instrucciones o en la forma de cargar PAIS. |
| `MINOR` | Para incorporaciones compatibles. Durante la serie `0.x` también puede incluir cambios incompatibles, que se deben explicar en el registro de cambios. |
| `PATCH` | Para correcciones y aclaraciones que conservan la compatibilidad. |

Registra los cambios aprobados bajo **Sin publicar**. Al preparar una
publicación, verifica la revisión de Git, mueve sus entradas a una sección con
la versión y la fecha, y etiqueta esa revisión.
