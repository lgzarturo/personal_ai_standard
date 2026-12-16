"""Contratos públicos de PAIS. Ejecutar con unittest discover desde la raíz."""

import re
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "adapters/skills/pais/SKILL.md"


def check_paths(content):
    if re.search(r"(?i)(?:[a-z]:[\\/]users[\\/]|/(?:home|users)/)[^/\\\s]+", content):
        raise ValueError("Ruta personal absoluta")


def check_links(page, text, root):
    for link in re.findall(r"\]\(([^)]+)\)", text):
        if link.startswith(("https://", "http://", "mailto:")):
            continue
        name, _, fragment = unquote(link).partition("#")
        target = (page.parent / name).resolve() if name else page
        if not target.is_relative_to(root) or not target.is_file():
            raise ValueError(f"{page}: enlace local inválido {link}")
        if fragment:
            titles = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.M)
            anchors = {re.sub(r"[^\w -]", "", t.lower()).replace(" ", "-") for t in titles}
            if fragment not in anchors:
                raise ValueError(f"{page}: sección ausente {link}")


def read(path):
    return path.read_text(encoding="utf-8")


class PaisTests(unittest.TestCase):
    def test_invalid_references_are_rejected(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            page = root / "README.md"
            page.write_text("# Título\n", encoding="utf-8")
            check_links(page, "[ok](#título)", root)
            for target in ("missing.md", "../README.md", "#missing"):
                with self.subTest(target=target), self.assertRaises(ValueError):
                    check_links(page, f"[enlace]({target})", root)

    def test_private_paths_are_rejected(self):
        for path in (r"C:\Users\ejemplo\pais", "/home/ejemplo/pais", "/Users/ejemplo/pais"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                check_paths(path)

    def test_public_documents(self):
        for folder in (".", "adapters", "calibration", "projects", "templates"):
            pages = ROOT.glob("*.md") if folder == "." else (ROOT / folder).rglob("*.md")
            for page in pages:
                with self.subTest(page=page):
                    text = read(page)
                    check_paths(text)
                    if page != SKILL:  # La skill enlaza a las referencias del ZIP.
                        check_links(page, text, ROOT)

    def test_bootstrap_and_catalog(self):
        bootstrap = read(ROOT / "BOOTSTRAP.md")
        for name in ("CORE.md", "LANGUAGE.md", "WRITING.md", "FEEDBACK.md", "projects/README.md"):
            self.assertIn(f"`{name}`", bootstrap)
            self.assertTrue(read(ROOT / name).strip())
        projects = ROOT / "projects"
        rows = re.findall(r"\| (https://github.com/[^ ]+) \| \[PROJECT_RULES.md\]\(([^)]+)\)",
                          read(projects / "README.md"))
        profiles = {p.relative_to(projects).as_posix() for p in projects.glob("*/PROJECT_RULES.md")}
        self.assertTrue(profiles)
        self.assertEqual({name for _, name in rows}, profiles)
        self.assertEqual(len(rows), len(profiles))
        for url, name in rows:
            self.assertIn(f"- Repository: {url}", read(projects / name).splitlines())

    def test_codex_budget(self):
        blocks = re.findall(r"```text\n(.*?)\n```", read(ROOT / "adapters/codex.md"), re.S)
        self.assertEqual(len(blocks), 1)
        self.assertIn("BOOTSTRAP.md", blocks[0])
        self.assertIn("$pais", blocks[0])
        self.assertLessEqual(len(blocks[0].encode("utf-8")), 640)

    def test_offline_packages(self):
        skill = read(SKILL)
        self.assertRegex(skill, r"^---\nname: pais\ndescription: \S[^\n]+\n---\n\s*# ")
        references = {"CORE.md", "LANGUAGE.md", "WRITING.md", "FEEDBACK.md",
                      "BOOTSTRAP.md", "projects/README.md", "LICENSE.txt"}
        references.update(p.relative_to(ROOT).as_posix() for p in ROOT.glob("projects/*/PROJECT_RULES.md"))
        for prefix in ("", "pais/"):
            with self.subTest(prefix=prefix), TemporaryDirectory() as directory:
                out = Path(directory) / "pais.zip"
                args = [sys.executable, str(ROOT / "adapters/package-skill.py"), str(out)]
                subprocess.run(args + (["--claude"] if prefix else []), check=True)
                with ZipFile(out) as archive:
                    self.assertIsNone(archive.testzip())
                    names = [prefix + "SKILL.md"] + [prefix + "references/" + n for n in references]
                    self.assertCountEqual(archive.namelist(), names)
                    for name in names:
                        body = archive.read(name).decode("utf-8")
                        self.assertTrue(body.strip(), name)
                        self.assertNotRegex(body, r"(?i)https?://|git@|ssh://")
                    self.assertEqual(archive.read(prefix + "SKILL.md").decode("utf-8"), skill)
                    archive.extractall(directory)
                root = (Path(directory) / prefix).resolve()
                for page in root.rglob("*.md"):
                    check_links(page, read(page), root)
