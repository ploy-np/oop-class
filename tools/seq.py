"""Tiny sequence-diagram-to-SVG drawer for the slides, in the same style as uml.py.

    svg = seq(lifelines, messages, frames=(), acts=())     # returns '<svg class="uml" ...>...</svg>'

A lifeline is a dict:
    name      text in the head ("bus : EventBus", ":Game", "PokéAPI")
    kind      "object" (default) | "actor" | "external" (a system outside the program) | "thread" (its own thread)
    tag       small text above the name (optional; "thread" shows «thread» by default)
    gap       extra space to its left (optional)
    hot, step as in uml.py

A message is a dict; messages are drawn one row each, top to bottom, in order:
    a, b      sender and receiver lifeline names (b is ignored for "self" and "note")
    label     text on the arrow
    kind      "sync" (filled head) | "async" (open head) | "return" (dashed, open head) | "self" | "note"
    until     index of the message that ends the activation this call starts (optional;
              by default a sync/self call is active until its matching return, or for a short moment)
    space     extra space above the row (optional)
    hot, step as in uml.py

A frame is a dict:
    kind      "loop" | "alt" | "opt" | "par"
    guard     text shown as [guard] (optional)
    first, last   indexes of the first and last messages inside it
    elses     list of (index, guard): a dashed line above that message starts the next operand
    left, right   lifeline names it spans (optional; worked out from the messages inside)
    step

acts: extra activations, as (lifeline name, first message index, last message index): e.g. a game loop
that is busy the whole time.

check(messages, *sources) checks that every call label names a function that the source files define or call.
"""
import html
import re

from uml import HOT, INK, MONO, MUTED, _e, _wrap

HEAD_H = 36        # height of a lifeline head
ROW = 34           # height of one message row
ACT = 12           # width of an activation bar
TOP = 14           # space above the heads
LINE = "#9AA5B8"


def _head_w(l):
    return max(96, len(l["name"]) * 8.6 + 26)


def _label_w(t):
    return len(t) * 7.5 + 16


def seq(lifelines, messages, frames=(), acts=(), pad=16, cls="uml", style="", width=None, min_gap=40, row=ROW):
    names = [l["name"] for l in lifelines]
    idx = {n: i for i, n in enumerate(names)}
    # --- horizontal: lifeline centres -------------------------------------------------
    xs = []
    for i, l in enumerate(lifelines):
        if i == 0:
            xs.append(pad + 40 + _head_w(l) / 2 + l.get("gap", 0))
        else:
            xs.append(xs[-1] + _head_w(lifelines[i - 1]) / 2 + _head_w(l) / 2 + min_gap + l.get("gap", 0))
    for m in messages:                                    # make room for labels
        if m.get("kind") in ("self", "note") or m["b"] == m["a"]:
            continue
        i, j = sorted((idx[m["a"]], idx[m["b"]]))
        need = _label_w(m.get("label", "")) + 30
        have = xs[j] - xs[i]
        if have < need:
            for k in range(j, len(xs)):
                xs[k] += need - have
    # --- vertical: rows ---------------------------------------------------------------
    starts, ends, elses = {}, {}, {}
    for f in frames:
        starts[f["first"]] = starts.get(f["first"], 0) + 1
        ends[f["last"]] = ends.get(f["last"], 0) + 1
        for i, _ in f.get("elses", ()):
            elses[i] = elses.get(i, 0) + 1
    ys = []
    y = TOP + HEAD_H + 22
    for i, m in enumerate(messages):
        y += m.get("space", 0) + 46 * starts.get(i, 0) + 40 * elses.get(i, 0)
        if m.get("kind") == "note":
            y += 4
        ys.append(y)
        y += row + (16 if m.get("kind") == "self" else 0) + (8 if m.get("kind") == "note" else 0) + 12 * ends.get(i, 0)
    bottom = y + 6
    # --- activations ------------------------------------------------------------------
    bars = []                                             # (lifeline, y1, y2, depth, step, hot)
    open_ = {n: [] for n in names}                        # stack of [y1, step, hot]

    def depth_at(n, yy):
        return sum(1 for (l, y1, y2, *_r) in bars if l == n and y1 - 0.1 <= yy <= y2 + 0.1) + \
            sum(1 for o in open_[n] if o[0] - 0.1 <= yy)

    for (n, i1, i2) in acts:
        bars.append((n, ys[i1] - 10, ys[i2] + 10, 0, None, False))
    pending_until = []
    for i, m in enumerate(messages):
        k = m.get("kind", "sync")
        for (n, at, item) in [p for p in pending_until if p[1] == i]:
            open_[n].remove(item)
            bars.append((n, item[0], ys[i], item[3], item[1], item[2]))
            pending_until.remove((n, at, item))
        if k == "return" and open_[m["a"]]:
            item = open_[m["a"]].pop()
            bars.append((m["a"], item[0], ys[i], item[3], item[1], item[2]))
        if k in ("sync", "self"):
            n = m["a"] if k == "self" else m["b"]
            y1 = ys[i] + (8 if k == "self" else 0)
            item = [y1, m.get("step"), m.get("hot"), depth_at(n, y1)]
            if "until" in m:
                open_[n].append(item)
                pending_until.append((n, m["until"], item))
            elif k == "self" or not any(mm.get("kind") == "return" and mm["a"] == n and mm["b"] == m["a"]
                                         for mm in messages[i + 1:]):
                bars.append((n, y1, y1 + (22 if k == "self" else 16), item[3], m.get("step"), m.get("hot")))
            else:
                open_[n].append(item)
    for n in names:
        for item in open_[n]:
            bars.append((n, item[0], bottom - 12, item[3], item[1], item[2]))

    def edge(n, yy, toward):                              # x where an arrow meets lifeline n at height yy
        x = xs[idx[n]]
        d = max([b[3] + 1 for b in bars if b[0] == n and b[1] - 0.5 <= yy <= b[2] + 0.5] or [0])
        if d == 0:
            return x
        right = x + (d - 1) * ACT / 2 + ACT / 2
        left = x + (d - 1) * ACT / 2 - ACT / 2
        return right if toward > x else left

    out = []
    tags = []
    # frames (drawn first, under everything)
    fdepth = []
    for f in frames:
        inner = [mm for mm in messages[f["first"]:f["last"] + 1]]
        cols = [idx[mm["a"]] for mm in inner] + [idx[mm["b"]] for mm in inner if mm.get("kind") not in ("self", "note")]
        lo = idx[f["left"]] if "left" in f else min(cols)
        hi = idx[f["right"]] if "right" in f else max(cols)
        nest = sum(1 for g in frames if g is not f and g["first"] <= f["first"] and g["last"] >= f["last"]
                   and (g["first"], -g["last"]) < (f["first"], -f["last"]))
        fdepth.append(nest)
        x1 = xs[lo] - 34 + nest * 8
        selfpad = 70 if any(mm.get("kind") == "self" and idx[mm["a"]] == hi for mm in inner) else 0
        x2 = max(xs[hi] + 34 - nest * 8 + selfpad, xs[hi] + 20)
        i0 = f["first"]
        outer = sum(1 for g in frames if g is not f and g["first"] == i0 and g["last"] > f["last"])
        y1 = ys[i0] - 42 - (4 if messages[i0].get("kind") == "note" else 0) - 46 * (starts[i0] - 1 - outer)
        lastm = messages[f["last"]]
        y2 = ys[f["last"]] + (30 if lastm.get("kind") == "self" else 14 if lastm.get("kind") == "note" else 12) + 4 + 12 * sum(
            1 for g in frames if g is not f and g["last"] == f["last"] and g["first"] > f["first"])
        tag = f["kind"]
        tw = len(tag) * 8.4 + 18
        out.append(_wrap(f'<rect x="{x1:.1f}" y="{y1:.1f}" width="{x2 - x1:.1f}" height="{y2 - y1:.1f}" fill="none" stroke="{INK}" stroke-width="1.3"/>', f))
        g = [f'<path d="M{x1:.1f},{y1:.1f} h{tw:.1f} v12 l-8,8 h{-(tw - 8):.1f} z" fill="#EEF4FE" stroke="{INK}" stroke-width="1.3"/>',
             f'<text x="{x1 + 7:.1f}" y="{y1 + 14.5:.1f}" font-size="13" font-weight="700" fill="{INK}">{_e(tag)}</text>']
        if f.get("guard"):
            gt = f"[{f['guard']}]"
            g.append(f'<rect x="{x1 + tw + 4:.1f}" y="{y1 + 3:.1f}" width="{len(gt) * 7.5 + 8:.1f}" height="17" fill="#FFFFFF" opacity=".9"/>'
                     f'<text x="{x1 + tw + 8:.1f}" y="{y1 + 15:.1f}" {MONO} font-size="12.5" fill="{MUTED}">{_e(gt)}</text>')
        for (i, guard) in f.get("elses", ()):
            ye = ys[i] - 40 - (4 if messages[i].get("kind") == "note" else 0)
            out.append(_wrap(f'<line x1="{x1:.1f}" y1="{ye:.1f}" x2="{x2:.1f}" y2="{ye:.1f}" stroke="{INK}" stroke-width="1.2" stroke-dasharray="6 4"/>', f))
            g.append(f'<rect x="{x1 + 4:.1f}" y="{ye + 3:.1f}" width="{len(guard) * 7.5 + 16:.1f}" height="17" fill="#FFFFFF" opacity=".9"/>'
                     f'<text x="{x1 + 8:.1f}" y="{ye + 15:.1f}" {MONO} font-size="12.5" fill="{MUTED}">[{_e(guard)}]</text>')
        tags.append(_wrap("".join(g), f))
    # lifelines
    for i, l in enumerate(lifelines):
        x, w = xs[i], _head_w(l)
        kind = l.get("kind", "object")
        col = HOT if l.get("hot") else INK
        sw = 2.4 if l.get("hot") else 1.5
        g = [f'<line x1="{x:.1f}" y1="{TOP + HEAD_H}" x2="{x:.1f}" y2="{bottom:.1f}" stroke="{LINE}" stroke-width="1.3" stroke-dasharray="6 5"/>']
        if kind == "actor":
            cy = TOP + 6
            g.append(f'<circle cx="{x:.1f}" cy="{cy:.1f}" r="6" fill="none" stroke="{col}" stroke-width="1.6"/>'
                     f'<path d="M{x:.1f},{cy + 6:.1f} v12 M{x - 9:.1f},{cy + 10:.1f} h18 M{x:.1f},{cy + 18:.1f} l-7,9 M{x:.1f},{cy + 18:.1f} l7,9" '
                     f'fill="none" stroke="{col}" stroke-width="1.6"/>'
                     f'<text x="{x:.1f}" y="{TOP + HEAD_H + 12:.1f}" text-anchor="middle" font-size="13.5" font-weight="700" fill="{INK}">{_e(l["name"])}</text>')
            g[0] = g[0].replace(f'y1="{TOP + HEAD_H}"', f'y1="{TOP + HEAD_H + 18}"')
        else:
            fill = "#FCE4EC" if l.get("hot") else "#F1F3F4" if kind == "external" else "#EEF4FE"
            dash = ' stroke-dasharray="5 3"' if kind == "external" else ""
            g.append(f'<rect x="{x - w / 2:.1f}" y="{TOP}" width="{w:.1f}" height="{HEAD_H}" rx="5" fill="{fill}" stroke="{col}" stroke-width="{sw}"{dash}/>')
            if kind == "thread":
                g.append(f'<path d="M{x - w / 2 + 6:.1f},{TOP} v{HEAD_H} M{x + w / 2 - 6:.1f},{TOP} v{HEAD_H}" stroke="{col}" stroke-width="1.2"/>')
            tag = l.get("tag", "«thread»" if kind == "thread" else "«external»" if kind == "external" else "")
            if tag:
                g.append(f'<text x="{x:.1f}" y="{TOP - 3}" text-anchor="middle" font-size="11" fill="{MUTED}">{_e(tag)}</text>')
            g.append(f'<text x="{x:.1f}" y="{TOP + 23}" text-anchor="middle" font-size="14.5" font-weight="700" fill="{INK}">{_e(l["name"])}</text>')
        out.append(_wrap("".join(g), l))
    # activation bars
    for (n, y1, y2, d, step, hot) in sorted(bars, key=lambda b: b[3]):
        x = xs[idx[n]] + d * ACT / 2 - ACT / 2
        rect = (f'<rect x="{x:.1f}" y="{y1:.1f}" width="{ACT}" height="{max(6, y2 - y1):.1f}" '
                f'fill="{"#FCE4EC" if hot else "#FFFFFF"}" stroke="{HOT if hot else INK}" stroke-width="1.3"/>')
        out.append(_wrap(rect, {"step": step}))
    # messages
    for i, m in enumerate(messages):
        k = m.get("kind", "sync")
        col = HOT if m.get("hot") else INK
        swid = 2.2 if m.get("hot") else 1.4
        sfx = "-hot" if m.get("hot") else ""
        y = ys[i]
        lab = m.get("label", "")
        if k == "note":
            n1 = idx[m["a"]]
            n2 = idx[m.get("b", m["a"])]
            lo, hi = min(n1, n2), max(n1, n2)
            tw = _label_w(lab) + 6
            if hi > lo:
                w = max(tw, xs[hi] - xs[lo] + 40)
                cx = (xs[lo] + xs[hi]) / 2
            else:                                         # one lifeline: the note starts just left of it
                w = tw
                cx = xs[lo] - 14 + w / 2
            g = (f'<path d="M{cx - w / 2:.1f},{y - 14:.1f} h{w - 10:.1f} l10,10 v{18:.1f} h{-w:.1f} z" fill="#FFFBEB" stroke="#C9B458" stroke-width="1.2"/>'
                 f'<text x="{cx:.1f}" y="{y + 5:.1f}" text-anchor="middle" font-size="13" fill="{INK}">{_e(lab)}</text>')
            out.append(_wrap(g, m))
            continue
        if k == "self":
            x = edge(m["a"], y - 2, 1e9)
            g = (f'<path d="M{x:.1f},{y:.1f} h30 v20 h-{30 - ACT / 2:.1f}" fill="none" stroke="{col}" stroke-width="{swid}" marker-end="url(#s-fill{sfx})"/>'
                 f'<text x="{x + 36:.1f}" y="{y + 14:.1f}" {MONO} font-size="12.5" fill="{col}">{_e(lab)}</text>')
            out.append(_wrap(g, m))
            continue
        xa0, xb0 = xs[idx[m["a"]]], xs[idx[m["b"]]]
        x1 = edge(m["a"], y, xb0)
        x2 = edge(m["b"], y + 1, xa0)
        dash = ' stroke-dasharray="6 4"' if k == "return" else ""
        mk = "fill" if k == "sync" else "open"
        g = (f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="{col}" stroke-width="{swid}"{dash} marker-end="url(#s-{mk}{sfx})"/>'
             f'<text x="{(x1 + x2) / 2:.1f}" y="{y - 6:.1f}" text-anchor="middle" {MONO} font-size="12.5" fill="{col}">{_e(lab)}</text>')
        out.append(_wrap(g, m))
    out += tags
    W = width or max(xs[-1] + _head_w(lifelines[-1]) / 2,
                     max([xs[idx[m["a"]]] + 50 + _label_w(m.get("label", "")) for m in messages if m.get("kind") == "self"] or [0]),
                     max([xs[idx[f.get("right", lifelines[-1]["name"])]] + 40 for f in frames] or [0])) + pad
    st = f' style="{style}"' if style else ""
    return (f'<svg class="{cls}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {bottom + 8:.0f}"{st}>'
            f"<defs>{DEFS}</defs>" + "".join(out) + "</svg>")


DEFS = "".join(
    f'<marker id="s-fill{s}" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="11" markerHeight="11" markerUnits="userSpaceOnUse" orient="auto">'
    f'<path d="M1,1 L11,6 L1,11 z" fill="{c}" stroke="{c}" stroke-width="1"/></marker>'
    f'<marker id="s-open{s}" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="11" markerHeight="11" markerUnits="userSpaceOnUse" orient="auto">'
    f'<path d="M1,1 L11,6 L1,11" fill="none" stroke="{c}" stroke-width="1.5"/></marker>'
    for s, c in (("", INK), ("-hot", HOT)))


_CALL = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\s*\(")


def check(messages, *sources, skip=()):
    """Every sync/async/self label that looks like a call must name a function the sources define or call.

    sources are source texts (str). Labels without "(" (HTTP lines, "Empty", values) are not checked.
    Returns the list of names checked, so a build can print it."""
    text = "\n".join(sources)
    checked = []
    for m in messages:
        if m.get("kind", "sync") not in ("sync", "async", "self"):
            continue
        found = _CALL.findall(m.get("label", ""))
        if not found:
            continue
        name = found[0]
        if name in skip:
            continue
        if not re.search(r"(def\s+|\.|\b)" + re.escape(name) + r"\s*\(", text):
            raise AssertionError(f"sequence diagram message {m['label']!r}: {name}() is not in the code")
        checked.append(name)
    return checked


if __name__ == "__main__":                                 # self-test: python3 tools/seq.py
    import xml.etree.ElementTree as ET
    ls = [{"name": "main", "kind": "actor"}, {"name": "p : Player"}, {"name": "bus : EventBus", "hot": True},
          {"name": "hud : Hud"}, {"name": "PokéAPI", "kind": "external"}, {"name": "w : Worker", "kind": "thread"}]
    ms = [{"a": "main", "b": "p : Player", "label": "update(dt)"},
          {"a": "p : Player", "label": "collect(coins)", "kind": "self"},
          {"a": "p : Player", "b": "bus : EventBus", "label": "publish(\"coin\", total=1)", "hot": True},
          {"a": "bus : EventBus", "b": "hud : Hud", "label": "on_coin(total=1)"},
          {"a": "hud : Hud", "b": "bus : EventBus", "label": "", "kind": "return"},
          {"a": "bus : EventBus", "b": "p : Player", "label": "", "kind": "return"},
          {"a": "p : Player", "b": "main", "label": "", "kind": "return"},
          {"a": "main", "b": "w : Worker", "label": "start()", "kind": "async"},
          {"a": "w : Worker", "b": "PokéAPI", "label": "GET /pokemon/25"},
          {"a": "PokéAPI", "b": "w : Worker", "label": "200 JSON", "kind": "return"},
          {"a": "main", "b": "hud : Hud", "label": "the game keeps drawing", "kind": "note"}]
    fs = [{"kind": "loop", "guard": "every frame", "first": 0, "last": 6},
          {"kind": "alt", "guard": "ok", "first": 8, "last": 10, "elses": [(10, "else")]}]
    svg = seq(ls, ms, fs, acts=[("main", 0, 10)])
    ET.fromstring(svg)
    src = "def update(self, dt):\n self.collect(coins)\n bus.publish('coin')\n def on_coin(self, total): pass\n t.start()"
    print("checked", check(ms, src))
    try:
        check([{"a": "x", "b": "y", "label": "nothere()"}], src)
        raise SystemExit("check() missed a name")
    except AssertionError:
        pass
    import sys
    if len(sys.argv) > 1:
        open(sys.argv[1], "w").write(svg)
    print("ok", len(svg), "bytes")
