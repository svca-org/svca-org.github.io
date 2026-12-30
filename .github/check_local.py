"""Check local links against the static tree without making network requests."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, unquote, urljoin, urlsplit

ROOT = "https://svca.org/"
HOSTS = {"svca.org", "www.svca.org", "svca-org.github.io"}


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.targets = Counter()
        self.links = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        targets = {attrs.get("id")}
        if tag == "a":
            targets.add(attrs.get("name"))
        self.targets.update(targets - {None, ""})
        line = self.getpos()[0]
        for key in ("href", "src", "poster"):
            if key in attrs:
                self.links.append((line, (attrs[key] or "").strip()))
        for candidate in (attrs.get("srcset") or "").split(","):
            if candidate.strip():
                self.links.append((line, candidate.split()[0]))


def problem(source, link, pages):
    if link in ("", "#"):
        return "empty or placeholder URL"
    if "{{" in link or "{%" in link:
        return  # Liquid expression, resolved by Jekyll
    base = ROOT + quote(str(source.parent)) + "/"
    url = urlsplit(urljoin(base, link))
    if url.hostname not in HOSTS or url.scheme not in ("http", "https"):
        return
    dest = Path(unquote(url.path).lstrip("/"))
    if ".." in dest.parts:
        return "invalid local path"
    if dest.is_dir():
        dest /= "index.html"
    if not dest.is_file():
        return "missing file"
    if url.fragment and dest in pages:
        target = unquote(url.fragment)
        count = pages[dest].targets[target]
        if count != 1:
            return f"{count} targets for fragment"


if __name__ == "__main__":
    pages = {path: Page(path) for path in Path(".").rglob("*.html")}
    errors = total = 0
    for source, page in pages.items():
        for line, link in page.links:
            total += 1
            error = problem(source, link, pages)
            if error:
                print(f"{source}:{line} {error} {link}")
                errors += 1
    print(f"{len(pages)} HTML files, {total} references scanned, {errors} local errors")
    raise SystemExit(bool(errors))
