"""Tiny Python syntax highlighter producing the theme's <pre class="code"> spans (k s c n f)."""
import html
import re

KW = set("def return for in if elif else import from with as while raise not and or is None True False lambda class pass try except finally yield break continue global nonlocal assert async await".split())
TOK = re.compile(r'(?P<c>#.*$)|(?P<s>[fr]?"[^"\n]*"|[fr]?\'[^\'\n]*\')|(?P<n>\b\d+(?:\.\d+)?\b)|(?P<id>[A-Za-z_]\w*)(?P<call>\s*\()?|(?P<o>.)', re.M)


def hl_line(line: str) -> str:
    out = []
    for m in TOK.finditer(line):
        if m.group("c") is not None:
            out.append(f'<span class="c">{html.escape(m.group("c"))}</span>')
        elif m.group("s") is not None:
            out.append(f'<span class="s">{html.escape(m.group("s"))}</span>')
        elif m.group("n") is not None:
            out.append(f'<span class="n">{m.group("n")}</span>')
        elif m.group("id") is not None:
            w = m.group("id")
            if w in KW:
                out.append(f'<span class="k">{w}</span>')
            elif m.group("call"):
                out.append(f'<span class="f">{w}</span>')
            else:
                out.append(html.escape(w))
            if m.group("call"):
                out.append(html.escape(m.group("call")))
        else:
            out.append(html.escape(m.group("o")))
    return "".join(out)


def hl(code: str, marks: dict[int, str] | None = None, cls: str = "code") -> str:
    """Highlight code. marks = {line index: smell text} wraps those lines in <span class="sm">."""
    lines = code.strip("\n").split("\n")
    body = []
    for i, line in enumerate(lines):
        h = hl_line(line)
        if marks and i in marks:
            h = f'<span class="sm" data-smell="{html.escape(marks[i])}">{h}</span>'
        body.append(h)
    return f'<pre class="{cls}">' + "\n".join(body) + "</pre>"
