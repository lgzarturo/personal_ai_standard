"""Medición de contexto para Codex. Solo la CLI necesita tiktoken."""

import argparse
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def compact_block(text):
    blocks = re.findall(r"```text\n(.*?)\n```", text, re.S)
    if len(blocks) != 1:
        raise ValueError("Se esperaba un único bloque compacto de Codex")
    return blocks[0]


def has_new_reason(before, after):
    def reasons(text):
        for line in text.splitlines():
            match = re.fullmatch(r"-\s+Context-budget:\s*(.+)", line.strip())
            if match:
                yield " ".join(match[1].casefold().split())

    section = re.search(r"^## Sin publicar[ \t]*$([\s\S]*?)(?=^## |\Z)", after, re.M)
    if not section:
        return False
    previous = set(reasons(before))
    return any(len(re.findall(r"[^\W_]", reason)) >= 20 and len(reason.split()) >= 4
               for reason in set(reasons(section[1])) - previous)


def check_budget(tokens, base=None, justified=False, global_tokens=None):
    if tokens > 200:
        raise ValueError("El bloque de PAIS supera 200 tokens")
    if global_tokens is not None and global_tokens > 1200:
        raise ValueError("El archivo global supera 1200 tokens")
    if base is not None and tokens * 10 > base * 11 and not justified:
        raise ValueError("Crecimiento superior al 10 %. Justifica el cambio en CHANGELOG.md")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="SHA completo de la base del PR")
    parser.add_argument("--global-file", type=Path, help="AGENTS.md global local")
    args = parser.parse_args()
    if args.base and not re.fullmatch(r"[0-9a-f]{40}", args.base):
        parser.error("SHA de base inválido")

    import tiktoken
    encoder = tiktoken.get_encoding("o200k_base")

    def count(text):
        return len(encoder.encode_ordinary(text))

    def read(name, revision=None):
        if revision:
            return subprocess.check_output(
                ["git", "show", f"{revision}:{name}"], cwd=ROOT, text=True, encoding="utf-8")
        return (ROOT / name).read_text(encoding="utf-8")

    tokens = count(compact_block(read("adapters/codex.md")))
    print(f"PAIS: {tokens}/200 tokens")
    base = global_tokens = None
    justified = False
    if args.base:
        base = count(compact_block(read("adapters/codex.md", args.base)))
        print(f"Base: {base} tokens")
        if tokens * 10 > base * 11:
            justified = has_new_reason(read("CHANGELOG.md", args.base), read("CHANGELOG.md"))
            if justified:
                print("Excepción de crecimiento pendiente de revisión humana en CHANGELOG.md")
    if args.global_file:
        global_tokens = count(args.global_file.read_text(encoding="utf-8"))
        print(f"Global: {global_tokens}/1200 tokens")
    check_budget(tokens, base, justified, global_tokens)


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        raise SystemExit(str(error)) from error
