"""Check internal links in the generated MkDocs site for broken targets."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

SITE = Path(__file__).resolve().parent.parent / "site-mkdocs"
LINK_RE = re.compile(r'href="([^"]+)"')


def resolve(base: Path, href: str) -> Path | None:
    parsed = urlparse(href)
    if parsed.scheme or parsed.netloc or href.startswith(("mailto:", "javascript:", "#")):
        return None
    path = unquote(parsed.path)
    if not path:
        return base
    if path.startswith("/"):
        relative = path.lstrip("/")
        prefix = "biotools-hub/"
        if relative.startswith(prefix):
            relative = relative[len(prefix) :]
        return SITE / relative
    return (base / path).resolve()


def main() -> int:
    if not SITE.is_dir():
        print(f"site not built: {SITE}")
        return 1
    broken: dict[str, set[str]] = {}
    total = 0
    for page in SITE.rglob("*.html"):
        text = page.read_text(encoding="utf-8", errors="replace")
        for href in LINK_RE.findall(text):
            if href.startswith(("#", "mailto:", "javascript:", "https://", "http://")):
                continue
            target = resolve(page.parent, href)
            if target is None:
                continue
            total += 1
            parsed = urlparse(href)
            fragment = parsed.fragment
            if not target.exists():
                if target.suffix == "" and target.with_suffix(".html").exists():
                    continue
                if target.is_dir() and (target / "index.html").exists():
                    continue
                broken.setdefault(str(page.relative_to(SITE)), set()).add(href)
                continue
            if fragment and target.is_file() and target.suffix == ".html":
                body = target.read_text(encoding="utf-8", errors="replace")
                if f'id="{fragment}"' not in body and f'name="{fragment}"' not in body:
                    broken.setdefault(str(page.relative_to(SITE)), set()).add(href + "#" + fragment)
    print(f"checked {total} internal links across {len(list(SITE.rglob('*.html')))} pages")
    print(f"broken: {sum(len(v) for v in broken.values())} in {len(broken)} pages")
    for page in sorted(broken):
        print(f"\n{page}")
        for href in sorted(broken[page])[:20]:
            print(f"  {href}")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
