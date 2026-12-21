# Claude Code

## Instalación directa

Con tu copia local de PAIS en `$HOME/.pais`, instala o actualiza el bloque
gestionado en `~/.claude/CLAUDE.md` y la skill en `~/.claude/skills/pais/`
(añade `--dry-run` para previsualizar):

- **macOS / Linux Fedora:** `python3 "$HOME/.pais/scripts/install.py" --agent claude-code`
- **Windows 11 (PowerShell):** `py "$HOME\.pais\scripts\install.py" --agent claude-code`

## Instalación manual

1. Añade la [instrucción base y la referencia local](README.md#instrucción-para-una-copia-local)
   a `~/.claude/CLAUDE.md`. Puedes importar `BOOTSTRAP.md`, `CORE.md` y
   `LANGUAGE.md` mediante `@ruta` para incluir su contenido al iniciar la sesión.
2. [Exporta la skill](README.md#exportar-e-instalar-la-skill) y descomprime
   `pais.zip` en `~/.claude/skills/pais/`.
3. Abre una sesión nueva y usa `/memory` para revisar qué archivos de
   instrucciones detectó Claude Code. Usa `/pais` para cargar la skill.

Para sesiones en la nube, usa una copia accesible desde ese entorno o la
skill de la cuenta de Claude habilitada para esa sesión.

[Instrucciones y memoria](https://code.claude.com/docs/en/memory) ·
[Skills en Claude Code](https://code.claude.com/docs/en/skills)
