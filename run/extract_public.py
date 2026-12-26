from __future__ import annotations

import html
import re
import sys
from pathlib import Path
from html.parser import HTMLParser


class VisibleText(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip = 0

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in {"script", "style", "svg", "noscript", "template"}:
            self.skip += 1
        if not self.skip and tag in {"p", "div", "li", "tr", "br", "h1", "h2", "h3", "h4", "h5", "h6", "pre", "code", "td", "th"}:
            self.parts.append("\n")
        if not self.skip and tag in {"td", "th"}:
            self.parts.append("\t")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "svg", "noscript", "template"} and self.skip:
            self.skip -= 1
        if not self.skip and tag in {"p", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "pre"}:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.skip:
            self.parts.append(data)


def clean_html(raw: str) -> str:
    parser = VisibleText()
    parser.feed(raw)
    text = "".join(parser.parts)
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def main() -> int:
    root = Path(sys.argv[1])
    for body in sorted(root.glob("*.body")):
        raw = body.read_text(encoding="utf-8", errors="replace")
        if body.name.endswith((".ps1.body", ".atom.body", ".mdx.body")) or raw.lstrip().startswith(("<?xml", "{")):
            text = raw
        else:
            text = clean_html(raw)
        out = body.with_suffix(".txt").with_suffix("")
        out = body.with_name(body.name[:-5] + ".txt")
        out.write_text(text, encoding="utf-8")
        print(f"{out.name}\t{len(text)}\tlines={text.count(chr(10))+1}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
