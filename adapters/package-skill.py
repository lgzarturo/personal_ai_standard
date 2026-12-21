"""Export the PAIS Skill and its Markdown references as an offline ZIP."""

import argparse
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "adapters/skills/pais/SKILL.md"
CORE_REFERENCES = (
    "BOOTSTRAP.md",
    "CORE.md",
    "LANGUAGE.md",
    "WRITING.md",
    "FEEDBACK.md",
    "projects/README.md",
)


def discover_references(root: Path = ROOT) -> tuple[str, ...]:
    """Return core references followed by all registered project profiles."""
    profiles = sorted(
        p.relative_to(root).as_posix() for p in root.glob("projects/*/PROJECT_RULES.md")
    )
    return CORE_REFERENCES + tuple(profiles)


def offline_text(path: Path, root: Path = ROOT) -> str:
    """Preserve project identities while removing remote source locations."""
    content = path.read_text(encoding="utf-8")
    content = re.sub(r"(?m)^- Website: https?://[^\r\n]+\n", "", content)
    content = content.replace("Base URL: https://github.com/", "Repository: GitHub ")
    content = re.sub(r"https://github\.com/([\w.-]+/[\w.-]+)", r"GitHub \1", content)
    if re.search(r"https?://|git@|ssh://", content, re.IGNORECASE):
        raise ValueError(f"Remote URL in {path.relative_to(root)}")
    return content


def collect_skill_files(root: Path = ROOT) -> dict[str, str]:
    """Collect normalized offline text files for the PAIS skill package."""
    skill_path = root / "adapters/skills/pais/SKILL.md"
    files = {"SKILL.md": offline_text(skill_path, root)}
    for name in discover_references(root):
        files[f"references/{name}"] = offline_text(root / name, root)
    files["references/LICENSE.txt"] = offline_text(root / "LICENSE", root)
    return files


def package_skill(output: Path, *, claude: bool, force: bool = False, root: Path = ROOT) -> None:
    prefix = "pais/" if claude else ""
    files = collect_skill_files(root)
    mode = "w" if force else "x"

    with ZipFile(output, mode=mode, compression=ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(prefix + name, content)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New ZIP file to create")
    parser.add_argument("--claude", action="store_true", help="Wrap the skill in a pais/ directory")
    parser.add_argument("--force", action="store_true", help="Overwrite the output ZIP if it exists")
    args = parser.parse_args()
    try:
        package_skill(args.output, claude=args.claude, force=args.force)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
