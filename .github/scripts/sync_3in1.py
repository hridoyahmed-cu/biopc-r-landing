"""Copy the 3-in-1 course site into public/3-in-one, adapted for this domain.

Usage: python sync_3in1.py <source checkout> <destination folder>

The source page uses relative paths (image/x.png). It is served here at
/3-in-one with no trailing slash, so those would resolve to the domain root and
404. Local paths are rewritten to /3-in-one/... and links to the bare domain are
pointed at the course. Exits non-zero, before touching the destination, if the
result would be broken.
"""
import re
import shutil
import sys
from pathlib import Path

BASE = "/3-in-one/"
SITE = "https://courses.biopc.org"
REQUIRED = ("index.html", "styles.css", "script.js")
WEB_TYPES = {
    ".html", ".css", ".js", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg",
    ".ico", ".avif", ".mp4", ".webm", ".woff", ".woff2", ".pdf",
}


def fail(message):
    print(f"::error::{message} Nothing was synced.")
    sys.exit(1)


def main():
    src, dest = Path(sys.argv[1]), Path(sys.argv[2])
    files = []
    for path in sorted(src.rglob("*")):
        rel = path.relative_to(src)
        if any(part.startswith(".") for part in rel.parts):
            continue  # .git, .github and other metadata must never be served
        if path.is_symlink():
            fail(f"Source contains a symlink ({rel}).")
        if not path.is_file():
            continue
        if path.suffix.lower() in WEB_TYPES:
            files.append(rel)
        else:
            print(f"Skipping non-web file: {rel}")

    names = {f.as_posix() for f in files}
    for name in REQUIRED:
        if name not in names or (src / name).stat().st_size == 0:
            fail(f"{name} is missing or empty in the source.")

    # Bytes in, bytes out, so line endings survive untouched.
    html = (src / "index.html").read_bytes().decode("utf-8")
    missing = []

    def rewrite(match):
        attr, value = match.group(1), match.group(2)
        if re.match(r"(?:[a-z][a-z0-9+.-]*:|//|/|#|$)", value, re.I):
            return match.group(0)
        path = re.sub(r"^\./", "", value)
        name = re.split(r"[?#]", path)[0].replace("%20", " ")
        if name not in names:
            if attr.lower() != "content":  # most meta content is plain text
                missing.append(value)
            return match.group(0)
        prefix = SITE + BASE if attr.lower() == "content" else BASE
        return f'{attr}="{prefix}{path}"'

    html = re.sub(r'(?<![\w-])(src|href|poster|content)="([^"]*)"', rewrite, html, flags=re.I)
    html = html.replace(f'"{SITE}/"', f'"{SITE}{BASE.rstrip("/")}"')

    if missing:
        fail(f"index.html refers to files that do not exist: {', '.join(missing)}.")
    for name in ("styles.css", "script.js"):
        if f'"{BASE}{name}' not in html:
            fail(f"index.html does not load {name}.")

    if dest.exists():
        shutil.rmtree(dest)
    for rel in files:
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / rel, target)
    (dest / "index.html").write_bytes(html.encode("utf-8"))
    print(f"Copied {len(files)} files to {dest}")


main()
