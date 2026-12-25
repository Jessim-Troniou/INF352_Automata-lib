"""Pure-Python drawing of an automaton (no Graphviz needed).

``render_svg`` places the states in columns by BFS distance from the initial
state and draws circles, curved/straight arrows and loops.  It is the fallback of
``svg()`` and the picture used by the HTML animation.
"""
from __future__ import annotations

import html
import math
from collections import defaultdict, deque
from typing import Dict, List, Tuple

from . import sorted_states, state_label, symbol_label

RADIUS = 22


def grouped_edges(fa) -> Dict[Tuple, List[str]]:
    """Group parallel edges: ``{(p, q): ['a', 'b']}`` (labels sorted, ε shown as ε).

    Complexity
    ----------
    O(|E|).
    """
    groups: Dict[Tuple, set] = defaultdict(set)
    for p, label, q in fa._edges():
        groups[(p, q)].add(symbol_label(label))
    return {key: sorted(v) for key, v in groups.items()}


def layered_layout(fa, dx: int = 130, dy: int = 95, margin: int = 70):
    """Return ``(positions, width, height, columns)``; columns follow BFS distance.

    ``positions`` maps a state to ``(x, y)`` and ``columns`` maps it to its column index.

    Complexity
    ----------
    O(|Q| + |E|).
    """
    graph = fa._adjacency()
    initial = fa._initial()
    layer = {initial: 0}
    queue = deque([initial])
    while queue:
        q = queue.popleft()
        for nxt in graph[q]:
            if nxt not in layer:
                layer[nxt] = layer[q] + 1
                queue.append(nxt)
    extra = max(layer.values()) + 1
    for q in sorted_states(fa.states):
        layer.setdefault(q, extra)
    columns: Dict[int, List] = defaultdict(list)
    for q in sorted_states(fa.states):
        columns[layer[q]].append(q)
    tallest = max(len(c) for c in columns.values())
    pos = {}
    for col, members in columns.items():
        offset = (tallest - len(members)) * dy / 2
        for row, q in enumerate(members):
            pos[q] = (margin + col * dx, margin + offset + row * dy)
    width = margin * 2 + (max(columns) * dx)
    height = margin * 2 + (tallest - 1) * dy + 30
    return pos, width, height, dict(layer)


def render_svg(fa) -> str:
    """Return a standalone SVG of the automaton (state ``i`` has id ``st<i>``).

    Complexity
    ----------
    O(|Q| + |E|).
    """
    pos, width, height, col = layered_layout(fa, dx=186, dy=122)
    order = sorted_states(fa.states)
    index = {q: i for i, q in enumerate(order)}
    finals = fa._finals()
    groups = grouped_edges(fa)
    jumps = [abs(col[q] - col[p]) for (p, q) in groups if p != q]
    # Route loops on the last column outwards, clear of vertical transitions.
    last = max(col.values())
    side_loops = {q for p, q in groups if p == q and col[q] == last}
    if side_loops:
        width += max(42, 16 + 6 * max(len(",".join(groups[q, q])) for q in side_loops))
    top = 20 if any(p == q and q not in side_loops for p, q in groups) else 0
    bottom = 18 * max(0, max(jumps or [0]) - 1)
    total = height + top + bottom
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
        'font-family="Helvetica, Arial, sans-serif" font-size="17">'
        % (width, total, width, total),
        "<style>.state circle{fill:#fff;stroke:#19364b;stroke-width:1.5}"
        ".state.active circle{fill:#ffda69;stroke:#825100;stroke-width:2.5}"
        ".state .lbl{stroke:none;font-weight:bold}.edge{fill:none;stroke:#19364b;stroke-width:1.65}"
        ".lbl{fill:#122e49;text-anchor:middle;paint-order:stroke;"
        "stroke:white;stroke-width:4px}</style>",
        '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
        'markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" '
        'fill="#19364b"/></marker></defs>',
    ]
    out.append('<g transform="translate(0,%d)">' % top)
    x0, y0 = pos[fa._initial()]
    out.append('<line class="edge" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" '
               'marker-end="url(#arrow)"/>'
               % (x0 - RADIUS - 38, y0, x0 - RADIUS - 1, y0))
    for (p, q), labels in groups.items():
        text = html.escape(",".join(labels))
        x1, y1 = pos[p]
        x2, y2 = pos[q]
        if p == q and q in side_loops:
            out.append(f'<path class="edge" d="M {x1+19} {y1-12} '
                       f'C {x1+74} {y1-46} {x1+74} {y1+46} {x1+20} {y1+12}" '
                       'marker-end="url(#arrow)"/>')
            out.append(f'<text class="lbl" x="{x1+62}" y="{y1-33}">{text}</text>')
            continue
        if p == q:
            out.append('<path class="edge" d="M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f" '
                       'marker-end="url(#arrow)"/>'
                       % (x1 - 11, y1 - RADIUS + 2, x1 - 32, y1 - 66,
                          x1 + 32, y1 - 66, x1 + 11, y1 - RADIUS - 1))
            out.append('<text class="lbl" x="%.1f" y="%.1f">%s</text>' % (x1, y1 - 62, text))
            continue
        dx_, dy_ = x2 - x1, y2 - y1
        length = math.hypot(dx_, dy_) or 1.0
        ux, uy = dx_ / length, dy_ / length
        nx, ny = -uy, ux
        sx, sy = x1 + ux * RADIUS, y1 + uy * RADIUS
        ex, ey = x2 - ux * (RADIUS + 2), y2 - uy * (RADIUS + 2)
        jump = col[q] - col[p]
        if (q, p) in groups or jump < 0 or jump >= 2:
            # opposite edges bulge on their own side; backward / long edges go round the nodes
            side = 1 if (q, p) in groups else -1
            depth = 46 if (q, p) in groups else 30 + 22 * abs(jump)
            cx, cy = (x1 + x2) / 2 + side * nx * depth, (y1 + y2) / 2 + side * ny * depth
            out.append('<path class="edge" d="M %.1f %.1f Q %.1f %.1f %.1f %.1f" '
                       'marker-end="url(#arrow)"/>' % (sx, sy, cx, cy, ex, ey))
            lx = (x1 + x2) / 2 + side * nx * (depth / 2 + 15)
            ly = (y1 + y2) / 2 + side * ny * (depth / 2 + 15)
        else:
            out.append('<line class="edge" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" '
                       'marker-end="url(#arrow)"/>' % (sx, sy, ex, ey))
            lx, ly = (x1 + x2) / 2 + nx * 17, (y1 + y2) / 2 + ny * 17
        out.append('<text class="lbl" x="%.1f" y="%.1f">%s</text>' % (lx, ly + 4, text))
    for q in order:
        x, y = pos[q]
        out.append('<g class="state" id="st%d"><circle cx="%.1f" cy="%.1f" r="%d"/>'
                   % (index[q], x, y, RADIUS))
        if q in finals:
            out.append('<circle cx="%.1f" cy="%.1f" r="%d"/>' % (x, y, RADIUS - 5))
        out.append('<text class="lbl" x="%.1f" y="%.1f">%s</text></g>'
                   % (x, y + 5, html.escape(state_label(q))))
    out.append("</g>")
    out.append("</svg>")
    return "\n".join(out)
