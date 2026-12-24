"""Tiny UML-to-SVG drawer for the slides: class, object and state diagrams with the six class-diagram arrows.

    svg = uml(boxes, links)            # returns '<svg class="uml" ...>...</svg>'

A box is a dict:
    name      text in the header (for an object: "ann : Player")
    x, y      top-left corner (the canvas grows to fit)
    attrs     list of attribute lines          (optional)
    methods   list of method lines             (optional)
    kind      "class" (default) | "abstract" | "protocol" | "object" | "state" | "start" | "note"
    w         fixed width (optional; otherwise measured from the text)
    hot       True draws it in pink (the part being discussed)
    step      n puts it in a fragment revealed at step n

A link is a dict:
    kind      "inherit" | "realize" | "assoc" | "aggregate" | "compose" | "depend" | "trans"
    a, b      box names. inherit/realize: a = subclass, b = base. aggregate/compose: a = whole, b = part.
              assoc/depend/trans: the arrow points at b.
    am, bm    multiplicity text at the a end / b end      (optional)
    label     text in the middle                         (optional)
    sa, sb    side of a / b to attach to: "top" "bottom" "left" "right" (optional; chosen automatically)
    oa, ob    offset along that side, -0.5 .. 0.5         (optional)
    hot, step as for boxes
"""
import html

CH = 7.6           # width of one monospace character at 13 px
HEAD = 30          # header height
ROW = 19           # one attribute or method line
PAD = 7            # padding inside a compartment
INK, HOT, MUTED, LINE = "#1A2B4C", "#E0006C", "#5F6368", "#D0D7E2"
MONO = 'font-family="Menlo, Consolas, monospace"'


def _e(s):
    return html.escape(str(s), quote=True)


def _size(b):
    if b.get("kind") == "start":
        return 22, 22
    lines = list(b.get("attrs", [])) + list(b.get("methods", []))
    title = 0 if b.get("kind") == "note" else len(b["name"]) * 9.2 + (8 if b.get("kind") in ("abstract", "protocol") else 0)
    if b.get("kind") in ("abstract", "protocol"):
        title = max(title, 12 * 7.2)
    w = b.get("w") or max(110, title + 28, max((len(t) for t in lines), default=0) * CH + 2 * PAD + 6)
    if b.get("kind") == "note":
        return w, 2 * PAD + len(b.get("attrs", [])) * ROW + 4
    head = HEAD + (14 if b.get("kind") in ("abstract", "protocol") else 0)
    if b.get("kind") == "state":
        return w, 40
    h = head
    if b.get("kind") == "object":
        h += (2 * PAD + len(b.get("attrs", [])) * ROW) if b.get("attrs") else 0
    else:
        h += 2 * PAD + max(1, len(b.get("attrs", []))) * ROW - (ROW - 6 if not b.get("attrs") else 0)
        h += 2 * PAD + max(1, len(b.get("methods", []))) * ROW - (ROW - 6 if not b.get("methods") else 0)
    return w, h


def _wrap(svg, item):
    if item.get("step") is not None:
        return f'<g class="fragment fade-only" data-step="{item["step"]}">{svg}</g>'
    return svg


def _box(b):
    x, y, w, h = b["x"], b["y"], b["_w"], b["_h"]
    kind = b.get("kind", "class")
    col = HOT if b.get("hot") else INK
    sw = 2.6 if b.get("hot") else 1.5
    out = []
    if kind == "start":
        return f'<circle cx="{x + 11}" cy="{y + 11}" r="10" fill="{INK}"/>'
    if kind == "note":
        out.append(f'<path d="M{x},{y} h{w - 14} l14,14 v{h - 14} h{-w} z" fill="#FFFBEB" stroke="#C9B458" stroke-width="1.2"/>')
        for i, t in enumerate(b.get("attrs", [])):
            out.append(f'<text x="{x + PAD + 2}" y="{y + PAD + 14 + i * ROW}" font-size="13.5" fill="{INK}">{_e(t)}</text>')
        return "".join(out)
    if kind == "state":
        fill = "#FCE4EC" if b.get("hot") else "#EEF4FE"
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="{fill}" stroke="{col}" stroke-width="{sw}"/>')
        out.append(f'<text x="{x + w / 2}" y="{y + 26}" text-anchor="middle" font-size="16" font-weight="700" fill="{INK}">{_e(b["name"])}</text>')
        return "".join(out)
    head = HEAD + (14 if kind in ("abstract", "protocol") else 0)
    hfill = "#FCE4EC" if b.get("hot") else "#FFF7D6" if kind == "protocol" else "#EEF4FE" if kind != "object" else "#F1F3F4"
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#FFFFFF"/>')
    out.append(f'<path d="M{x},{y + head} v{-(head - 6)} a6,6 0 0 1 6,-6 h{w - 12} a6,6 0 0 1 6,6 v{head - 6} z" fill="{hfill}"/>')
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="none" stroke="{col}" stroke-width="{sw}"/>')
    ty = y + 20
    if kind in ("abstract", "protocol"):
        out.append(f'<text x="{x + w / 2}" y="{y + 15}" text-anchor="middle" font-size="11.5" fill="{MUTED}">«{kind}»</text>')
        ty = y + 33
    style = ' font-style="italic"' if kind == "abstract" else ""
    deco = ' text-decoration="underline"' if kind == "object" else ""
    out.append(f'<text x="{x + w / 2}" y="{ty}" text-anchor="middle" font-size="15.5" font-weight="700" fill="{INK}"{style}{deco}>{_e(b["name"])}</text>')
    cy = y + head
    comps = [b.get("attrs", [])] if kind == "object" else [b.get("attrs", []), b.get("methods", [])]
    for ci, comp in enumerate(comps):
        if kind == "object" and not comp:
            break
        out.append(f'<line x1="{x}" y1="{cy}" x2="{x + w}" y2="{cy}" stroke="{col if b.get("hot") else "#B8C2D3"}" stroke-width="1"/>')
        for i, t in enumerate(comp):
            ital = ' font-style="italic"' if t.endswith("{abstract}") else ""
            out.append(f'<text x="{x + PAD + 2}" y="{cy + PAD + 13 + i * ROW}" {MONO} font-size="13" fill="#202124"{ital}>{_e(t)}</text>')
        cy += 2 * PAD + max(1, len(comp)) * ROW - (ROW - 6 if not comp else 0)
    return "".join(out)


def _anchor(b, side, off=0.0):
    x, y, w, h = b["x"], b["y"], b["_w"], b["_h"]
    if side == "top":
        return x + w / 2 + off * w, y
    if side == "bottom":
        return x + w / 2 + off * w, y + h
    if side == "left":
        return x, y + h / 2 + off * h
    return x + w, y + h / 2 + off * h


def _auto_sides(a, b):
    if b["y"] >= a["y"] + a["_h"] + 8:
        return "bottom", "top"
    if a["y"] >= b["y"] + b["_h"] + 8:
        return "top", "bottom"
    return ("right", "left") if b["x"] > a["x"] else ("left", "right")


def _route(p1, s1, p2, s2):
    (x1, y1), (x2, y2) = p1, p2
    v1, v2 = s1 in ("top", "bottom"), s2 in ("top", "bottom")
    if v1 and v2:
        ym = (y1 + y2) / 2
        return [(x1, y1), (x1, ym), (x2, ym), (x2, y2)]
    if not v1 and not v2:
        xm = (x1 + x2) / 2
        return [(x1, y1), (xm, y1), (xm, y2), (x2, y2)]
    if v1:
        return [(x1, y1), (x1, y2), (x2, y2)]
    return [(x1, y1), (x2, y1), (x2, y2)]


def _clean(pts):
    out = [pts[0]]
    for p in pts[1:]:
        if abs(p[0] - out[-1][0]) > 0.5 or abs(p[1] - out[-1][1]) > 0.5:
            out.append(p)
    return out


def _end_label(pts, at_start, text, color):
    (xa, ya), (xb, yb) = (pts[0], pts[1]) if at_start else (pts[-1], pts[-2])
    dx, dy = xb - xa, yb - ya
    n = max(1e-6, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / n, dy / n
    px, py = xa + ux * 22, ya + uy * 22
    if abs(ux) > abs(uy):          # horizontal segment: put the text above
        return f'<text x="{px}" y="{py - 7}" text-anchor="middle" font-size="13" font-weight="700" fill="{color}">{_e(text)}</text>'
    return f'<text x="{px + 8}" y="{py + 4}" font-size="13" font-weight="700" fill="{color}">{_e(text)}</text>'


def _link(l, boxes):
    a, b = boxes[l["a"]], boxes[l["b"]]
    sa, sb = _auto_sides(a, b)
    sa, sb = l.get("sa", sa), l.get("sb", sb)
    p1, p2 = _anchor(a, sa, l.get("oa", 0)), _anchor(b, sb, l.get("ob", 0))
    pts = _clean(_route(p1, sa, p2, sb))
    kind = l["kind"]
    hot = l.get("hot")
    col = HOT if hot else INK
    dash = ' stroke-dasharray="7 5"' if kind in ("realize", "depend") else ""
    sfx = "-hot" if hot else ""
    m_end = {"inherit": "tri", "realize": "tri", "assoc": "open", "depend": "open", "trans": "open",
             "aggregate": "open", "compose": "open"}[kind]
    m_start = {"aggregate": "dia", "compose": "fdia"}.get(kind)
    if kind in ("aggregate", "compose") and not l.get("nav", False):
        m_end = None
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    attrs = f'marker-end="url(#u-{m_end}{sfx})"' if m_end else ""
    if m_start:
        attrs += f' marker-start="url(#u-{m_start}{sfx})"'
    out = [f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{2.4 if hot else 1.5}"{dash} {attrs}/>']
    if l.get("am"):
        out.append(_end_label(pts, True, l["am"], col))
    if l.get("bm"):
        out.append(_end_label(pts, False, l["bm"], col))
    if l.get("label"):
        i = (len(pts) - 1) // 2
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        mx, my = (x1 + x2) / 2 + l.get("lx", 0), (y1 + y2) / 2 + l.get("ly", 0)
        t = l["label"]
        tw = len(t) * 7.4 + 10
        out.append(f'<rect x="{mx - tw / 2}" y="{my - 11}" width="{tw}" height="20" rx="4" fill="#FFFFFF" opacity=".92"/>'
                   f'<text x="{mx}" y="{my + 4}" text-anchor="middle" {MONO} font-size="12.5" fill="{col}">{_e(t)}</text>')
    return "".join(out)


DEFS = "".join(
    f'<marker id="u-tri{s}" viewBox="0 0 14 14" refX="13" refY="7" markerWidth="15" markerHeight="15" markerUnits="userSpaceOnUse" orient="auto">'
    f'<path d="M1,1 L13,7 L1,13 z" fill="#FFFFFF" stroke="{c}" stroke-width="1.4"/></marker>'
    f'<marker id="u-open{s}" viewBox="0 0 14 14" refX="13" refY="7" markerWidth="13" markerHeight="13" markerUnits="userSpaceOnUse" orient="auto">'
    f'<path d="M1,1 L13,7 L1,13" fill="none" stroke="{c}" stroke-width="1.6"/></marker>'
    f'<marker id="u-dia{s}" viewBox="0 0 22 12" refX="1" refY="6" markerWidth="22" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto">'
    f'<path d="M1,6 L11,1 L21,6 L11,11 z" fill="#FFFFFF" stroke="{c}" stroke-width="1.4"/></marker>'
    f'<marker id="u-fdia{s}" viewBox="0 0 22 12" refX="1" refY="6" markerWidth="22" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto">'
    f'<path d="M1,6 L11,1 L21,6 L11,11 z" fill="{c}" stroke="{c}" stroke-width="1.4"/></marker>'
    for s, c in (("", INK), ("-hot", HOT)))


def uml(boxes, links=(), pad=14, cls="uml", style="", width=None, height=None):
    bx = {}
    for b in boxes:
        b = dict(b)
        b["_w"], b["_h"] = _size(b)
        bx[b["name"]] = b
    W = width or max(b["x"] + b["_w"] for b in bx.values()) + pad
    H = height or max(b["y"] + b["_h"] for b in bx.values()) + pad
    parts = [_wrap(_link(l, bx), l) for l in links] + [_wrap(_box(b), b) for b in bx.values()]
    st = f' style="{style}"' if style else ""
    return (f'<svg class="{cls}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}"{st}'
            f'><defs>{DEFS}</defs>' + "".join(parts) + "</svg>")


def arrow_icon(kind, w=150, h=30):
    """A short sample of one arrow, for the legend table."""
    boxes = {"A": {"x": 0, "y": 0, "_w": 1, "_h": h}, "B": {"x": w - 1, "y": 0, "_w": 1, "_h": h}}
    body = _link({"kind": kind, "a": "A", "b": "B", "sa": "right", "sb": "left"}, boxes)
    return (f'<svg class="uml bare" xmlns="http://www.w3.org/2000/svg" viewBox="-2 0 {w + 4} {h}" style="width:{w}px">'
            f"<defs>{DEFS}</defs>{body}</svg>")


def size_of(box):
    """(width, height) a box will get: handy for placing boxes next to each other."""
    return _size(box)
