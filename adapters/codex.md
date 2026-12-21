# Codex

## Instalación directa

Con tu copia local de PAIS en `$HOME/.pais`, instala o actualiza el bloque
compacto en `~/.codex/AGENTS.md` (o `AGENTS.override.md` si ya tiene
contenido, respetando `CODEX_HOME`) y la skill en `~/.agents/skills/pais/`
(añade `--dry-run` para previsualizar):

```sh
# macOS / Linux Fedora
python3 "$HOME/.pais/scripts/install.py" --agent codex
```

```powershell
# Windows 11 (PowerShell)
py "$HOME\.pais\scripts\install.py" --agent codex
```

## Instalación manual

1. Usa el [bloque compacto](#contexto-global-compacto) en `~/.codex/AGENTS.md`
   o su equivalente bajo `CODEX_HOME`. Si existe un `AGENTS.override.md` global
   con contenido, úsalo en su lugar.
2. [Exporta la skill](README.md#exportar-e-instalar-la-skill) y descomprime
   `pais.zip` en `~/.agents/skills/pais/`.
3. Abre una sesión nueva fuera de PAIS. Comprueba las instrucciones
   globales y selecciona `$pais` si quieres invocar la skill de forma explícita.

## Contexto global compacto

Sustituye `RUTA_ABSOLUTA_A_PAIS` por la ruta de tu copia local. Si ya tienes
las instrucciones base y la referencia local de PAIS, reemplaza solo esas
dos secciones. Conserva las reglas de otros proyectos y herramientas.

```text
# Personal AI Standard (PAIS)

Usa español neutro. Respeta mis instrucciones, mi voz y las convenciones del proyecto.
Distingue hechos de supuestos, aporta evidencia y prioriza corrección, simplicidad y seguridad.
Si tienes dudas, pregunta antes de actuar para clarificar el plan.
Respeta los controles y pide aprobación antes de cambiar reglas permanentes.
Al iniciar, lee `RUTA_ABSOLUTA_A_PAIS/BOOTSTRAP.md` y aplica `CORE.md` y `LANGUAGE.md` de esa copia.
Usa `$pais` para redacción, evaluación o reglas de proyecto. Reutiliza lo ya leído.
Si falta una fuente, avisa y aplica las reglas disponibles.
```

Comprueba en una sesión nueva que una consulta general omita los perfiles.
En una tarea de proyecto, verifica que solo se consulte el perfil correspondiente
si figura en el catálogo. Si la skill no está instalada, sigue las referencias
de `BOOTSTRAP.md` en la copia local.

Para una sesión remota, configura la copia y las instrucciones donde se
ejecute Codex, o usa una skill disponible para esa sesión.

[Archivos AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md) ·
[Skills personales y de proyecto](https://learn.chatgpt.com/docs/customization/overview)
