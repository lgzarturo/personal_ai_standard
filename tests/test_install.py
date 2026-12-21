"""Pruebas del instalador multiplataforma, empaquetado --force y regla de clarificación."""

import importlib.util
import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "scripts/install.py"
PACKAGER = ROOT / "adapters/package-skill.py"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def run_cli(script, *args, env=None):
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    return subprocess.run(
        [sys.executable, str(script), *args],
        cwd=ROOT,
        env=merged_env,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


class PackageSkillForceTests(unittest.TestCase):
    def test_force_overwrites_existing_zip(self):
        with TemporaryDirectory() as directory:
            out = Path(directory) / "pais.zip"
            first = run_cli(PACKAGER, str(out))
            self.assertEqual(first.returncode, 0, first.stderr)

            second = run_cli(PACKAGER, str(out))
            self.assertNotEqual(second.returncode, 0)

            forced = run_cli(PACKAGER, str(out), "--force")
            self.assertEqual(forced.returncode, 0, forced.stderr)


class InstallTests(unittest.TestCase):
    def test_status_and_dry_run_make_no_writes(self):
        with TemporaryDirectory() as directory:
            home = Path(directory)
            (home / ".claude").mkdir()
            (home / ".codex").mkdir()

            status = run_cli(INSTALLER, "--home", str(home), "--status")
            self.assertEqual(status.returncode, 0, status.stderr)
            self.assertIn("claude-code", status.stdout)
            self.assertIn("codex", status.stdout)

            dry = run_cli(INSTALLER, "--home", str(home), "--agent", "detected", "--dry-run")
            self.assertEqual(dry.returncode, 0, dry.stderr)
            self.assertIn("[dry-run]", dry.stdout)
            self.assertFalse((home / ".claude" / "CLAUDE.md").exists())
            self.assertFalse((home / ".claude" / "skills" / "pais").exists())
            self.assertFalse((home / ".codex" / "AGENTS.md").exists())
            self.assertFalse((home / ".agents" / "skills" / "pais").exists())

    def test_install_all_is_idempotent_and_preserves_user_content(self):
        with TemporaryDirectory() as directory:
            home = Path(directory)
            claude_md = home / ".claude" / "CLAUDE.md"
            claude_md.parent.mkdir(parents=True)
            claude_md.write_text("# Regla personal previa\n\nNo borrar.\n", encoding="utf-8")

            gemini_md = home / ".gemini" / "GEMINI.md"
            gemini_md.parent.mkdir(parents=True)
            gemini_md.write_text("Preferencia previa de Gemini.\n", encoding="utf-8")

            opencode_md = home / ".config" / "opencode" / "AGENTS.md"
            opencode_md.parent.mkdir(parents=True)
            opencode_md.write_text("Preferencia previa de OpenCode.\n", encoding="utf-8")

            first = run_cli(INSTALLER, "--home", str(home), "--agent", "all")
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertIn("User Rules", first.stdout)
            self.assertIn("muse skills install", first.stdout)

            # Preserva contenido previo y usa marcadores gestionados
            claude_text = claude_md.read_text(encoding="utf-8")
            self.assertIn("# Regla personal previa", claude_text)
            self.assertEqual(claude_text.count("<!-- PAIS:START -->"), 1)
            self.assertIn(ROOT.resolve().as_posix(), claude_text)

            gemini_text = gemini_md.read_text(encoding="utf-8")
            self.assertIn("Preferencia previa de Gemini.", gemini_text)
            self.assertEqual(gemini_text.count("<!-- PAIS:START -->"), 1)

            opencode_text = opencode_md.read_text(encoding="utf-8")
            self.assertIn("Preferencia previa de OpenCode.", opencode_text)
            self.assertEqual(opencode_text.count("<!-- PAIS:START -->"), 1)

            # Antigravity conserva frontmatter always_on
            agy_rules = home / ".gemini" / "config" / "rules" / "pais.md"
            agy_text = agy_rules.read_text(encoding="utf-8")
            self.assertTrue(agy_text.startswith("---\ntrigger: always_on\n---\n"))
            self.assertEqual(agy_text.count("<!-- PAIS:START -->"), 1)

            # Reinstalación idempotente no duplica el bloque
            second = run_cli(INSTALLER, "--home", str(home), "--agent", "all")
            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertEqual(claude_md.read_text(encoding="utf-8"), claude_text)
            self.assertEqual(agy_rules.read_text(encoding="utf-8"), agy_text)

            # Limpieza de archivos obsoletos en skill
            stale = home / ".claude" / "skills" / "pais" / "references" / "obsoleto.md"
            stale.write_text("viejo", encoding="utf-8")
            stale_dir = home / ".claude" / "skills" / "pais" / "old_dir"
            stale_dir.mkdir()
            (stale_dir / "tmp.txt").write_text("viejo", encoding="utf-8")

            third = run_cli(INSTALLER, "--home", str(home), "--agent", "claude-code")
            self.assertEqual(third.returncode, 0, third.stderr)
            self.assertFalse(stale.exists())
            self.assertFalse(stale_dir.exists())

            # Uninstall elimina bloque PAIS y skill, conservando contenido ajeno
            removed = run_cli(
                INSTALLER,
                "--home",
                str(home),
                "--agent",
                "claude-code",
                "--agent",
                "agy",
                "--uninstall",
            )
            self.assertEqual(removed.returncode, 0, removed.stderr)
            remaining_claude = claude_md.read_text(encoding="utf-8")
            self.assertIn("# Regla personal previa", remaining_claude)
            self.assertNotIn("<!-- PAIS:START -->", remaining_claude)
            self.assertFalse((home / ".claude" / "skills" / "pais").exists())
            self.assertFalse(agy_rules.exists())
            self.assertFalse((home / ".gemini" / "config" / "skills" / "pais").exists())

    def test_codex_override_and_codex_home(self):
        installer = load_module("pais_install", INSTALLER)
        with TemporaryDirectory() as directory:
            home = Path(directory) / "home"
            codex_home = Path(directory) / "custom-codex"
            codex_home.mkdir(parents=True)
            override = codex_home / "AGENTS.override.md"
            override.write_text("# Override global\n", encoding="utf-8")

            with mock.patch.dict(os.environ, {"CODEX_HOME": str(codex_home)}, clear=False):
                targets = installer.build_targets(home, use_env=True)
            self.assertEqual(targets["codex"].detect_dir, codex_home)
            self.assertEqual(targets["codex"].rules_path, override)

            # Si AGENTS.override.md está vacío, cae a AGENTS.md
            override.write_text("   \n", encoding="utf-8")
            with mock.patch.dict(os.environ, {"CODEX_HOME": str(codex_home)}, clear=False):
                targets = installer.build_targets(home, use_env=True)
            self.assertEqual(targets["codex"].rules_path, codex_home / "AGENTS.md")

    def test_clarification_rule_present(self):
        core = (ROOT / "CORE.md").read_text(encoding="utf-8")
        adapters_readme = (ROOT / "adapters/README.md").read_text(encoding="utf-8")
        codex_md = (ROOT / "adapters/codex.md").read_text(encoding="utf-8")
        skill_md = (ROOT / "adapters/skills/pais/SKILL.md").read_text(encoding="utf-8")

        self.assertIn("pregunta antes de actuar para clarificar el plan de acción", core)
        self.assertIn("pregunta antes de actuar para clarificar el plan de acción", adapters_readme)
        self.assertIn("pregunta antes de actuar para clarificar el plan", codex_md)
        self.assertIn("pregunta al usuario", skill_md)
