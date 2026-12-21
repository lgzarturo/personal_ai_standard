"""Cross-OS CLI installer for PAIS global rules and offline skill files."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import importlib.util
import os
from pathlib import Path
import re
import shutil
import sys


REPO_ROOT = Path(__file__).resolve().parents[1]
START_MARKER = "<!-- PAIS:START -->"
END_MARKER = "<!-- PAIS:END -->"
AGY_FRONTMATTER = "---\ntrigger: always_on\n---\n\n"
PLACEHOLDER = "RUTA_ABSOLUTA_A_PAIS"
AGENT_ALIASES = {"agy": "antigravity"}
CANONICAL_AGENTS = (
    "antigravity",
    "claude-code",
    "codex",
    "gemini-cli",
    "opencode",
    "cursor",
    "muse",
)

_MARKER_RE = re.compile(
    rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}",
    re.DOTALL,
)


@dataclass(frozen=True)
class AgentTarget:
    name: str
    detect_dir: Path
    rules_path: Path | None
    skill_dir: Path | None
    style: str = "standard"  # "standard" | "codex" | "antigravity"
    manual_rules_note: str | None = None
    manual_skill_note: str | None = None


def _load_package_skill(pais_root: Path):
    module_path = pais_root / "adapters" / "package-skill.py"
    spec = importlib.util.spec_from_file_location("pais_package_skill", module_path)
    if spec is None or spec.loader is None:
        raise ValueError(f"No se pudo cargar {module_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _extract_text_block(markdown: str, heading: str) -> str:
    section_re = re.compile(
        rf"^## {re.escape(heading)}[ \t]*$(.*?)(?=^## |\Z)",
        re.MULTILINE | re.DOTALL,
    )
    match = section_re.search(markdown)
    if not match:
        raise ValueError(f"No se encontró la sección '## {heading}'")
    blocks = re.findall(r"```text\n(.*?)\n```", match.group(1), re.DOTALL)
    if len(blocks) != 1:
        raise ValueError(
            f"Se esperaba un único bloque text en '## {heading}' (hallados: {len(blocks)})"
        )
    return blocks[0]


def load_instruction_blocks(pais_root: Path) -> dict[str, str]:
    adapters_readme = (pais_root / "adapters" / "README.md").read_text(encoding="utf-8")
    codex_md = (pais_root / "adapters" / "codex.md").read_text(encoding="utf-8")
    local_path = pais_root.resolve().as_posix()

    base = _extract_text_block(adapters_readme, "Instrucción base permanente")
    local = _extract_text_block(adapters_readme, "Instrucción para una copia local")
    codex = _extract_text_block(codex_md, "Contexto global compacto")

    return {
        "standard": f"{base}\n\n{local.replace(PLACEHOLDER, local_path)}",
        "codex": codex.replace(PLACEHOLDER, local_path),
    }


def _xdg_base(home: Path, app: str, *, use_env: bool) -> Path:
    if use_env:
        xdg = os.environ.get("XDG_CONFIG_HOME", "").strip()
        if xdg:
            return Path(xdg) / app
    return home / ".config" / app


def build_targets(home: Path, *, use_env: bool = True) -> dict[str, AgentTarget]:
    codex_base = (
        Path(os.environ["CODEX_HOME"].strip())
        if use_env and os.environ.get("CODEX_HOME", "").strip()
        else home / ".codex"
    )
    override = codex_base / "AGENTS.override.md"
    codex_rules = (
        override
        if override.is_file() and override.read_text(encoding="utf-8").strip()
        else codex_base / "AGENTS.md"
    )

    opencode_base = _xdg_base(home, "opencode", use_env=use_env)
    muse_base = _xdg_base(home, "muse", use_env=use_env)

    return {
        "antigravity": AgentTarget(
            name="antigravity",
            detect_dir=home / ".gemini" / "config",
            rules_path=home / ".gemini" / "config" / "rules" / "pais.md",
            skill_dir=home / ".gemini" / "config" / "skills" / "pais",
            style="antigravity",
        ),
        "claude-code": AgentTarget(
            name="claude-code",
            detect_dir=home / ".claude",
            rules_path=home / ".claude" / "CLAUDE.md",
            skill_dir=home / ".claude" / "skills" / "pais",
        ),
        "codex": AgentTarget(
            name="codex",
            detect_dir=codex_base,
            rules_path=codex_rules,
            skill_dir=home / ".agents" / "skills" / "pais",
            style="codex",
        ),
        "gemini-cli": AgentTarget(
            name="gemini-cli",
            detect_dir=home / ".gemini",
            rules_path=home / ".gemini" / "GEMINI.md",
            skill_dir=home / ".gemini" / "skills" / "pais",
        ),
        "opencode": AgentTarget(
            name="opencode",
            detect_dir=opencode_base,
            rules_path=opencode_base / "AGENTS.md",
            skill_dir=opencode_base / "skills" / "pais",
        ),
        "cursor": AgentTarget(
            name="cursor",
            detect_dir=home / ".cursor",
            rules_path=None,
            skill_dir=home / ".cursor" / "skills" / "pais",
            manual_rules_note="User Rules se pegan manualmente en Cursor (Customize -> Rules -> User Rules).",
        ),
        "muse": AgentTarget(
            name="muse",
            detect_dir=muse_base,
            rules_path=muse_base / "AGENTS.md",
            skill_dir=None,
            manual_skill_note="Instala la skill con: muse skills install RUTA_AL_DIRECTORIO_PAIS --scope user",
        ),
    }


def _wrap_block(content: str) -> str:
    return f"{START_MARKER}\n{content.strip()}\n{END_MARKER}"


def _write_text_lf(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def _has_managed_block(path: Path | None) -> bool:
    if path is None or not path.is_file():
        return False
    return bool(_MARKER_RE.search(path.read_text(encoding="utf-8")))


def _skill_installed(skill_dir: Path | None) -> bool:
    return skill_dir is not None and (skill_dir / "SKILL.md").is_file()


def _upsert_rules(target: AgentTarget, block_text: str, *, dry_run: bool) -> str:
    if target.rules_path is None:
        return f"manual: {target.manual_rules_note}"

    path = target.rules_path
    wrapped = _wrap_block(block_text)

    if path.is_file():
        existing = path.read_text(encoding="utf-8")
        if _MARKER_RE.search(existing):
            updated = _MARKER_RE.sub(lambda _: wrapped, existing, count=1)
            action = "sin cambios" if updated == existing else "actualizar"
        else:
            trimmed = existing.rstrip("\r\n")
            if trimmed:
                updated = f"{trimmed}\n\n{wrapped}\n"
            elif target.style == "antigravity":
                updated = f"{AGY_FRONTMATTER}{wrapped}\n"
            else:
                updated = f"{wrapped}\n"
            action = "agregar"
    else:
        if target.style == "antigravity":
            updated = f"{AGY_FRONTMATTER}{wrapped}\n"
        else:
            updated = f"{wrapped}\n"
        action = "crear"

    if not dry_run and action != "sin cambios":
        _write_text_lf(path, updated)
    return f"{action}: {path}"


def _strip_managed_block(existing: str, *, antigravity: bool) -> tuple[str | None, bool]:
    if not _MARKER_RE.search(existing):
        return existing, False
    remaining = _MARKER_RE.sub("", existing, count=1)
    remaining = re.sub(r"\n{3,}", "\n\n", remaining).strip()
    if not remaining:
        return None, True
    if antigravity and re.fullmatch(r"---\s*trigger:\s*always_on\s*---", remaining):
        return None, True
    return remaining + "\n", True


def _uninstall_rules(target: AgentTarget, *, dry_run: bool) -> str:
    if target.rules_path is None:
        return f"manual: {target.manual_rules_note}"
    path = target.rules_path
    if not path.is_file():
        return f"ausente: {path}"
    existing = path.read_text(encoding="utf-8")
    remaining, changed = _strip_managed_block(
        existing,
        antigravity=(target.style == "antigravity"),
    )
    if not changed:
        return f"sin bloque PAIS: {path}"
    if remaining is None:
        if not dry_run:
            path.unlink()
        return f"eliminar: {path}"
    if not dry_run:
        _write_text_lf(path, remaining)
    return f"limpiar: {path}"


def _sync_skill(
    target: AgentTarget,
    skill_files: dict[str, str],
    *,
    dry_run: bool,
) -> str:
    if target.skill_dir is None:
        return f"manual: {target.manual_skill_note}"

    skill_dir = target.skill_dir
    expected = {Path(rel).as_posix() for rel in skill_files}
    written = 0
    removed = 0

    for rel, content in skill_files.items():
        dest = skill_dir / rel
        if dest.is_file() and dest.read_text(encoding="utf-8") == content:
            continue
        written += 1
        if not dry_run:
            _write_text_lf(dest, content)

    if skill_dir.is_dir():
        for item in sorted(skill_dir.rglob("*"), reverse=True):
            rel = item.relative_to(skill_dir).as_posix()
            if item.is_file() and rel not in expected:
                removed += 1
                if not dry_run:
                    item.unlink()
            elif item.is_dir():
                if not dry_run:
                    try:
                        item.rmdir()
                    except OSError:
                        pass

    return f"sincronizar ({written} actualizados, {removed} eliminados): {skill_dir}"


def _uninstall_skill(target: AgentTarget, *, dry_run: bool) -> str:
    if target.skill_dir is None:
        return f"manual: {target.manual_skill_note}"
    skill_dir = target.skill_dir
    if not skill_dir.exists():
        return f"ausente: {skill_dir}"
    if not dry_run:
        shutil.rmtree(skill_dir)
    return f"eliminar: {skill_dir}"


def resolve_selected_agents(
    requested: list[str],
    targets: dict[str, AgentTarget],
) -> list[AgentTarget]:
    selected: list[str] = []
    for raw in requested:
        token = raw.strip().lower()
        if token == "all":
            names = list(CANONICAL_AGENTS)
        elif token == "detected":
            names = [name for name in CANONICAL_AGENTS if targets[name].detect_dir.exists()]
        else:
            canonical = AGENT_ALIASES.get(token, token)
            if canonical not in targets:
                valid = ", ".join((*CANONICAL_AGENTS, "agy", "detected", "all"))
                raise ValueError(f"Agente desconocido: '{raw}'. Opciones: {valid}")
            names = [canonical]
        for name in names:
            if name not in selected:
                selected.append(name)
    return [targets[name] for name in selected]


def print_status(targets: dict[str, AgentTarget]) -> None:
    print(f"{'Agente':<13} {'Detectado':<10} {'Reglas':<11} {'Skill':<10} Rutas")
    for name in CANONICAL_AGENTS:
        target = targets[name]
        detected = "sí" if target.detect_dir.exists() else "no"
        if target.rules_path is None:
            rules_state = "manual"
        elif _has_managed_block(target.rules_path):
            rules_state = "instalada"
        else:
            rules_state = "ausente"
        if target.skill_dir is None:
            skill_state = "manual"
        elif _skill_installed(target.skill_dir):
            skill_state = "instalada"
        else:
            skill_state = "ausente"
        paths = []
        if target.rules_path is not None:
            paths.append(str(target.rules_path))
        if target.skill_dir is not None:
            paths.append(str(target.skill_dir))
        print(f"{name:<13} {detected:<10} {rules_state:<11} {skill_state:<10} {' | '.join(paths)}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--agent",
        action="append",
        default=[],
        help="Agente objetivo (repetible): antigravity/agy, claude-code, codex, gemini-cli, opencode, cursor, muse, detected o all.",
    )
    parser.add_argument(
        "--status",
        action="store_true",
        help="Mostrar agentes detectados y el estado actual de PAIS.",
    )
    parser.add_argument(
        "--uninstall",
        action="store_true",
        help="Eliminar el bloque PAIS y la skill de los agentes seleccionados.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Mostrar las acciones planificadas sin modificar archivos.",
    )
    parser.add_argument(
        "--home",
        type=Path,
        default=None,
        help="Sobrescribir el directorio home del usuario.",
    )
    parser.add_argument(
        "--pais-root",
        type=Path,
        default=REPO_ROOT,
        help="Ruta a la copia local de PAIS (por defecto la raíz de este repo).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    use_env = args.home is None
    home = args.home.resolve() if args.home is not None else Path.home().resolve()
    pais_root = args.pais_root.resolve()

    if not pais_root.is_dir():
        parser.error(f"Ruta PAIS inválida: {pais_root}")

    targets = build_targets(home, use_env=use_env)

    if args.uninstall and not args.agent:
        parser.error("--uninstall requiere al menos un --agent.")

    if not args.agent:
        print_status(targets)
        if not args.status:
            print("\nSugerencia: usa --agent detected --dry-run para previsualizar la instalación.")
        return 0

    try:
        selected = resolve_selected_agents(args.agent, targets)
    except ValueError as error:
        parser.error(str(error))

    if not selected:
        print("No se detectaron agentes compatibles en este equipo.")
        return 0

    prefix = "[dry-run] " if args.dry_run else ""

    if args.uninstall:
        for target in selected:
            print(f"[{target.name}]")
            print(f"  {prefix}reglas -> {_uninstall_rules(target, dry_run=args.dry_run)}")
            print(f"  {prefix}skill  -> {_uninstall_skill(target, dry_run=args.dry_run)}")
        return 0

    try:
        blocks = load_instruction_blocks(pais_root)
        packager = _load_package_skill(pais_root)
        skill_files = packager.collect_skill_files(pais_root)
    except (OSError, ValueError) as error:
        print(f"Error preparando PAIS: {error}", file=sys.stderr)
        return 1

    for target in selected:
        block = blocks["codex"] if target.style == "codex" else blocks["standard"]
        print(f"[{target.name}]")
        print(f"  {prefix}reglas -> {_upsert_rules(target, block, dry_run=args.dry_run)}")
        print(f"  {prefix}skill  -> {_sync_skill(target, skill_files, dry_run=args.dry_run)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
