"""Landing-page static checks (no dependencies).

Run: python3 scripts/validate.py [repo-root]
Checks:
  - required files exist (pages, styles, theme.js, favicons, CNAME)
  - CNAME is a bare hostname (no scheme, no path)
  - every HTML page has lang, viewport, title, theme-color meta, theme.js
  - every internal href/src resolves to a file in the repo
  - every #fragment link resolves to an id in its target page
  - internal same-site links use https and directory links end with '/'
  - paired legal pages carry the same policy prose
External http(s)/mailto:/tel:/data: links are skipped (lychee territory).
Exit 1 on any error; warnings go to stdout but do not fail.
"""
import re
import sys
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent

REQUIRED_PAGES = [
    "index.html",
    "about/index.html",
    "agreement/index.html",
    "features/index.html",
    "privacy/index.html",
    "privacy/play-store.html",
    "support/index.html",
    "terms/index.html",
]
REQUIRED = REQUIRED_PAGES + [
    "styles.css",
    "assets/theme.js",
    "assets/favicon.png",
    "assets/apple-touch-icon.png",
    "CNAME",
]
SHARED_PROSE = [
    ("privacy/index.html", "privacy/play-store.html"),
]
EXCLUDED_DIRS = {".git", "node_modules"}


def discover_pages():
    pages = []
    for path in ROOT.rglob("*.html"):
        parts = path.relative_to(ROOT).parts
        if any(part in EXCLUDED_DIRS or part.startswith(".") for part in parts):
            continue
        pages.append(path.relative_to(ROOT).as_posix())
    return sorted(pages)


def tag_token(tag, attrs):
    rendered = " ".join(f'{key}="{value}"' for key, value in sorted(attrs))
    return f"<{tag} {rendered}>" if rendered else f"<{tag}>"


class Collector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []  # (attr, value, line)
        self.scripts = []  # (src, line)
        self.ids = set()
        self.metas = []
        self.html_lang = None
        self.title = None
        self.prose = None
        self._in_title = False
        self._prose_parts = None
        self._prose_div_depth = 0

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        pos = self.getpos()[0]
        if tag == "html":
            self.html_lang = d.get("lang")
        if tag == "title":
            self._in_title = True
        if tag == "meta":
            key = d.get("name") or d.get("property")
            if key:
                self.metas.append((key, d.get("content"), d.get("media")))
            if key in ("og:url", "og:image", "twitter:url") and d.get("content"):
                self.refs.append((key, d["content"], pos))
        if tag == "a" and d.get("href"):
            self.refs.append(("href", d["href"], pos))
        if tag == "link" and d.get("href"):
            self.refs.append(("href", d["href"], pos))
        if tag in ("img", "script", "source") and d.get("src"):
            self.refs.append(("src", d["src"], pos))
        if tag == "script" and d.get("src"):
            self.scripts.append((d["src"], pos))
        if d.get("id"):
            self.ids.add(d["id"])
        if self._prose_parts is not None:
            self._prose_parts.append(tag_token(tag, attrs))
            if tag == "div":
                self._prose_div_depth += 1
        elif tag == "div" and "prose" in (d.get("class") or "").split():
            self._prose_parts = [tag_token(tag, attrs)]
            self._prose_div_depth = 1

    def handle_data(self, data):
        if self._in_title:
            self.title = (self.title or "") + data
        if self._prose_parts is not None:
            self._prose_parts.append(data)

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if self._prose_parts is not None:
            self._prose_parts.append(f"</{tag}>")
            if tag == "div":
                self._prose_div_depth -= 1
                if self._prose_div_depth == 0:
                    self.prose = " ".join("".join(self._prose_parts).split())
                    self._prose_parts = None


def parse(page: Path) -> Collector:
    c = Collector()
    c.feed(page.read_text(encoding="utf-8"))
    return c


@dataclass
class Link:
    kind: str  # "void", "external", "invalid", or "internal"
    path: str = ""
    fragment: str = ""
    target_rel: str | None = None
    target_is_page: bool = False
    secure: bool = True
    error: str = ""


def resolve_target_path(path: str, page_rel: str):
    """Return (repo-relative target, is_page_index) or (None, False) if it escapes."""
    if path.startswith("/"):
        rel = path.lstrip("/")
        if rel == "":
            return "index.html", True
        candidate = ROOT / rel
        if candidate.is_dir():
            return f"{rel.rstrip('/')}/index.html", True
        try:
            target_rel = candidate.resolve().relative_to(ROOT.resolve()).as_posix()
        except ValueError:
            return None, False
        return target_rel, target_rel.endswith("/index.html")

    base = (ROOT / page_rel).parent
    target = (base / path).resolve()
    try:
        relative = target.relative_to(ROOT.resolve())
    except ValueError:
        return None, False
    target_rel = relative.as_posix()
    if target.is_dir():
        return f"{target_rel.rstrip('/')}/index.html", True
    return target_rel, target_rel.endswith("/index.html")


def classify_ref(ref: str, page_rel: str, site_host: str) -> Link:
    value = ref.strip()
    if not value or value.lower().startswith(("mailto:", "tel:", "data:")):
        return Link("void")
    try:
        parsed = urlsplit(value)
    except ValueError:
        return Link("invalid", error="is not a valid URL")
    scheme = parsed.scheme.lower()
    if scheme in ("mailto", "tel", "data"):
        return Link("void")
    if scheme and scheme not in ("http", "https"):
        return Link("invalid", error="uses an unsupported link scheme")

    host = (parsed.hostname or "").lower()
    secure = True
    if parsed.netloc or scheme:
        if host != site_host.lower():
            return Link("external")
        if scheme != "https":
            secure = False
        path = parsed.path or "/"
    else:
        path = parsed.path

    if path:
        target_rel, target_is_page = resolve_target_path(path, page_rel)
        if target_rel is None:
            return Link("invalid", error="leaves the site root")
    else:
        target_rel, target_is_page = page_rel, False

    return Link(
        kind="internal",
        path=path,
        fragment=parsed.fragment,
        target_rel=target_rel,
        target_is_page=target_is_page,
        secure=secure,
    )


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    for rel in REQUIRED:
        if not (ROOT / rel).is_file():
            errors.append(f"missing required file: {rel}")

    site_host = ""
    cname = ROOT / "CNAME"
    if cname.is_file():
        body = cname.read_text(encoding="utf-8").strip()
        if not body or "/" in body or body.startswith(("http", " ")):
            errors.append(f"CNAME must be a bare hostname, got: {body!r}")
        else:
            site_host = body

    pages = discover_pages()
    id_cache: dict[str, set[str]] = {}
    prose_cache: dict[str, str | None] = {}

    def ids_of(rel: str) -> set[str]:
        if rel not in id_cache:
            p = ROOT / rel
            id_cache[rel] = parse(p).ids if p.is_file() else set()
        return id_cache[rel]

    for page_rel in pages:
        page = ROOT / page_rel
        try:
            col = parse(page)
        except Exception as e:  # noqa: BLE001
            errors.append(f"{page_rel}: unparsable HTML: {e}")
            continue
        prose_cache[page_rel] = col.prose
        if col.html_lang != "en":
            errors.append(f"{page_rel}: <html lang> must be 'en'")
        if not (col.title or "").strip():
            errors.append(f"{page_rel}: missing <title>")
        for meta_key in ("viewport", "theme-color"):
            if not any(
                key == meta_key and (content or "").strip()
                for key, content, _ in col.metas
            ):
                errors.append(f"{page_rel}: missing {meta_key} meta")
        if not any(
            classify_ref(src, page_rel, site_host).target_rel == "assets/theme.js"
            for src, _ in col.scripts
        ):
            errors.append(f"{page_rel}: missing script tag for theme.js")
        for attr, ref, line in col.refs:
            link = classify_ref(ref, page_rel, site_host)
            if link.kind == "invalid":
                errors.append(
                    f"{page_rel}:{line}: {attr}={ref!r} {link.error}"
                )
                continue
            if link.kind != "internal":
                continue
            if not link.secure:
                errors.append(
                    f"{page_rel}:{line}: internal link {ref!r} must use https"
                )
            if (
                link.target_rel is not None
                and link.target_is_page
                and link.path
                and not link.path.endswith(("/", "index.html"))
            ):
                errors.append(
                    f"{page_rel}:{line}: internal page link {ref!r} must end with '/' "
                    "so it does not redirect through HTTP"
                )
            if link.target_rel is None:
                continue
            if not (ROOT / link.target_rel).is_file():
                errors.append(
                    f"{page_rel}:{line}: broken {attr}={ref!r} -> {link.target_rel!r} missing"
                )
                continue
            if link.fragment and link.fragment not in ids_of(link.target_rel):
                # tolerate top-level route anchors handled client-side? none here.
                errors.append(
                    f"{page_rel}:{line}: {attr}={ref!r} fragment "
                    f"#{link.fragment} not found in {link.target_rel}"
                )

    for left, right in SHARED_PROSE:
        if not (ROOT / left).is_file() or not (ROOT / right).is_file():
            continue
        pair_ok = True
        for rel in (left, right):
            if prose_cache.get(rel) is None:
                errors.append(f"{rel}: missing or unclosed .prose block")
                pair_ok = False
        if pair_ok and prose_cache[left] != prose_cache[right]:
            errors.append(f"{left} and {right} must carry the same policy text")

    for e in errors:
        print(f"ERROR {e}")
    for w in warnings:
        print(f"WARN {w}")
    print(f"checked {len(pages)} pages, {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
