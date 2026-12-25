"""Drawing: DOT, TikZ, LaTeX, SVG/PNG/PDF and an HTML animation (items 40, 41).

``dot()`` and ``tikz()`` are plain text generators, so they never need Graphviz.
``svg()`` uses the ``dot`` program when it is found (environment variable
``GRAPHVIZ_DOT`` or ``PATH``) and falls back to a built-in drawing otherwise.
``png()`` and ``pdf()`` need Graphviz.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from typing import TYPE_CHECKING, Optional, Union

from ...utils import sorted_states, state_label
from ...utils.layout import grouped_edges, layered_layout, render_svg

if TYPE_CHECKING:
    import graphviz


def _dot_executable() -> Optional[str]:
    """Locate the Graphviz executable on the configured path."""
    return os.environ.get("GRAPHVIZ_DOT") or shutil.which("dot")


def _quote(text: str) -> str:
    """Escape a label for use in a quoted DOT string."""
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


_LATEX = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
          "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\^{}"}


def _latex_escape(text: str) -> str:
    """Escape text for inclusion in a LaTeX label."""
    return "".join(_LATEX.get(ch, ch) for ch in text)


class VisualisationMixin:
    """Export of the transition graph."""

    def dot(self) -> str:
        """Return the Graphviz DOT source (parallel edges merged: ``a,b``).

        Complexity
        ----------
        O(|Q| log |Q| + |E|).
        """
        order = sorted_states(self.states)
        ids = {q: "s%d" % i for i, q in enumerate(order)}
        finals = self._finals()
        lines = ["digraph automaton {", "  rankdir=LR;",
                 "  __start__ [shape=point style=invis];",
                 "  __start__ -> %s;" % ids[self._initial()]]
        for q in order:
            shape = "doublecircle" if q in finals else "circle"
            lines.append("  %s [label=%s shape=%s];" % (ids[q], _quote(state_label(q)), shape))
        for (p, q), labels in sorted(grouped_edges(self).items(),
                                     key=lambda kv: (ids[kv[0][0]], ids[kv[0][1]])):
            lines.append("  %s -> %s [label=%s];" % (ids[p], ids[q], _quote(",".join(labels))))
        lines.append("}")
        return "\n".join(lines)

    def graph(self) -> graphviz.Source:
        """Return a ``graphviz.Source`` (needs the optional ``graphviz`` Python package).

        Complexity
        ----------
        O(|Q| + |E|).
        """
        try:
            import graphviz
        except ImportError as exc:  # pragma: no cover - depends on the environment
            raise ImportError("pip install graphviz to use graph()") from exc
        return graphviz.Source(self.dot())

    def _render(self, fmt: str) -> bytes:
        """Run Graphviz on the DOT description and return the rendered bytes."""
        exe = _dot_executable()
        if exe is None:
            raise RuntimeError(
                "Graphviz ('dot') not found: install it and add it to the PATH, or set the "
                "GRAPHVIZ_DOT environment variable to the dot executable.")
        done = subprocess.run([exe, "-T" + fmt], input=self.dot().encode("utf-8"),
                              capture_output=True, check=True)
        return done.stdout

    def svg(self, path: Optional[str] = None, engine: str = "auto") -> str:
        """Return the SVG text (and write it to ``path`` when given).

        ``engine="auto"`` uses Graphviz if available, ``"graphviz"`` requires it,
        ``"builtin"`` always uses the pure-Python drawing.

        Complexity
        ----------
        O(|Q| + |E|) for the built-in drawing (Graphviz layout otherwise).
        """
        if engine not in ("auto", "graphviz", "builtin"):
            raise ValueError("engine must be 'auto', 'graphviz' or 'builtin'")
        if engine == "graphviz" or (engine == "auto" and _dot_executable()):
            text = self._render("svg").decode("utf-8")
        else:
            text = render_svg(self)
        if path:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(text)
        return text

    def png(self, path: Optional[str] = None) -> Union[bytes, str]:
        """Return PNG bytes, or write them to ``path`` and return the path (needs Graphviz).

        Complexity
        ----------
        O(|Q| + |E|) plus the Graphviz layout.
        """
        data = self._render("png")
        if path:
            with open(path, "wb") as handle:
                handle.write(data)
            return path
        return data

    def pdf(self, path: Optional[str] = None) -> Union[bytes, str]:
        """Return PDF bytes, or write them to ``path`` and return the path (needs Graphviz).

        Complexity
        ----------
        O(|Q| + |E|) plus the Graphviz layout.
        """
        data = self._render("pdf")
        if path:
            with open(path, "wb") as handle:
                handle.write(data)
            return path
        return data

    def tikz(self) -> str:
        """Return a ``tikzpicture`` (needs ``\\usetikzlibrary{automata}`` in the document).

        States are laid out in columns by BFS distance from the initial state.

        Complexity
        ----------
        O(|Q| log |Q| + |E|).
        """
        pos, _w, _h, col = layered_layout(self, dx=130, dy=95, margin=0)
        order = sorted_states(self.states)
        names = {q: "s%d" % i for i, q in enumerate(order)}
        finals, initial = self._finals(), self._initial()
        groups = grouped_edges(self)
        lines = ["\\begin{tikzpicture}[->,>={Stealth[round]},shorten >=1pt,auto,semithick,"
                 "initial text=]"]
        for q in order:
            x, y = pos[q]
            style = "state" + (",initial" if q == initial else "")
            style += ",accepting" if q in finals else ""
            lines.append("  \\node[%s] (%s) at (%.2f,%.2f) {%s};"
                         % (style, names[q], x / 45.0, -y / 45.0, _latex_escape(state_label(q))))
        lines.append("  \\path")
        for (p, q), labels in groups.items():
            text = ", ".join("$\\varepsilon$" if lab == "ε" else _latex_escape(lab)
                             for lab in labels)
            jump = col[q] - col[p]
            if p == q:
                opts = "[loop above]"
            elif (q, p) in groups:
                opts = "[bend left]"
            elif jump < 0 or jump >= 2:
                opts = "[bend left=%d]" % (25 + 10 * min(abs(jump), 4))
            else:
                opts = ""
            lines.append("    (%s) edge %s node {%s} (%s)" % (names[p], opts, text, names[q]))
        lines.append("  ;")
        lines.append("\\end{tikzpicture}")
        return "\n".join(lines)

    def latex(self) -> str:
        """Return a complete standalone LaTeX document drawing the automaton.

        Complexity
        ----------
        O(|Q| log |Q| + |E|).
        """
        return ("\\documentclass[tikz,border=6pt]{standalone}\n"
                "\\usetikzlibrary{automata,positioning,arrows.meta}\n"
                "\\begin{document}\n" + self.tikz() + "\n\\end{document}\n")

    def animate(self, word: Union[str, list], path: Optional[str] = None) -> str:
        """Return a self-contained HTML page that animates the reading of ``word``.

        Buttons step through the letters; the active states are highlighted.  The
        drawing is the built-in one, so no Graphviz or network access is needed.

        Complexity
        ----------
        O(|word| · (|Q| + |E|)) plus the drawing.
        """
        run = self.run(word)
        order = sorted_states(self.states)
        index = {q: i for i, q in enumerate(order)}
        steps = [sorted(index[q] for q in conf) for conf in run.configurations]
        payload = json.dumps({"word": list(run.word), "steps": steps, "accepted": run.accepted,
                              "error": run.error}).replace("</", "<\\/")
        page = _ANIMATION.replace("__SVG__", render_svg(self)).replace("__DATA__", payload)
        if path:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(page)
        return page


_ANIMATION = """<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>Lecture pas à pas</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
*{box-sizing:border-box}
body{margin:0;color:#122e49;font:16px system-ui,sans-serif}
main{max-width:680px;background:white;border:1px solid #c4d6dc;border-radius:12px;
margin:4px auto;overflow:hidden;text-align:center}
header,footer{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;
gap:8px;padding:12px 18px;background:#f0f6f7}
header{font-weight:600}
#word{display:flex;gap:6px;flex-wrap:wrap}
#word span{min-width:36px;padding:6px 9px;border-radius:6px;background:white;
border:1px solid #b2c7ce;font:bold 20px monospace}
#word span.done{background:#09695f;color:white;border-color:#09695f}
#word span.next{background:#ffda69;border-color:#825100}
svg{display:block;margin:auto;max-width:100%;height:auto}
#controls{display:flex;flex-wrap:wrap;gap:6px;justify-content:center}
button{color:#19364b;background:white;font:600 15px system-ui;border:1px solid #9bb9c2;
border-radius:6px;padding:8px 11px;cursor:pointer}
button:hover{background:#e2f5ee}
button:disabled{opacity:.5;cursor:default}
#next{background:#09695f;color:white;border-color:#09695f}
#next:hover{background:#084e48}
#verdict{font-weight:700;color:#09695f}
#verdict.rejected{color:#a12722}
@media(max-width:600px){footer{justify-content:center}}
</style></head><body>
<main><header><div id="word"></div><div id="progress"></div></header>
__SVG__
<footer><div id="controls" lang="en">
<button id="prev">◀︎ Back</button><button id="play">▶︎ Play</button>
<button id="next">Next ▶︎</button><button id="reset">⟲ Reset</button></div>
<div id="verdict" role="status"></div></footer></main>
<script>
const data = __DATA__;
let i = 0, timer = null;
const wordBox = document.getElementById('word');
data.word.forEach((a, k) => { const s = document.createElement('span'); s.textContent = a || 'ε';
  wordBox.appendChild(s); });
if (!data.word.length) wordBox.textContent = 'ε (mot vide)';
function show() {
  document.querySelectorAll('.state').forEach(g => g.classList.remove('active'));
  (data.steps[i] || []).forEach(k => document.getElementById('st' + k).classList.add('active'));
  [...wordBox.children].forEach((s, k) => {
    s.className = k < i ? 'done' : (k === i ? 'next' : ''); });
  const last = i >= data.steps.length - 1;
  document.getElementById('progress').textContent = 'Lecture ' + i + ' / ' + data.word.length;
  document.getElementById('prev').disabled = i === 0;
  document.getElementById('next').disabled = last;
  document.getElementById('play').disabled = data.steps.length < 2;
  const verdict = document.getElementById('verdict');
  verdict.classList.toggle('rejected', last && !data.accepted);
  verdict.textContent = last
    ? (data.accepted ? 'Word accepted ✔'
       : 'Word rejected ✘' + (data.error ? ' (' + data.error + ')' : ''))
    : (i === 0 ? 'Départ' : 'Symbole lu · ' + data.word[i - 1]);
  if (last) stop();
}
function next() { if (i < data.steps.length - 1) { i++; show(); } else stop(); }
function stop() { if (timer) { clearInterval(timer); timer = null;
  document.getElementById('play').textContent = '▶︎ Play'; } }
document.getElementById('next').onclick = () => { stop(); next(); };
document.getElementById('prev').onclick = () => { stop(); if (i > 0) { i--; show(); } };
document.getElementById('reset').onclick = () => { stop(); i = 0; show(); };
document.getElementById('play').onclick = () => { if (timer) { stop(); return; }
  if (i === data.steps.length - 1) { i = 0; show(); }
  document.getElementById('play').textContent = '⏸︎ Pause'; timer = setInterval(next, 900); };
show();
</script></body></html>
"""
