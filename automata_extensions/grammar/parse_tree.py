"""Derivations and derivation (parse) trees of a context-free grammar."""
from __future__ import annotations

import html
import shutil
import subprocess
from dataclasses import dataclass
from typing import List, Optional, Tuple


@dataclass(frozen=True)
class Rule:
    """A production ``lhs -> rhs`` (``rhs == ()`` is the empty word)."""

    lhs: str
    rhs: Tuple[str, ...]

    def __str__(self) -> str:
        """Display the production with an arrow and an explicit empty word."""
        return "%s -> %s" % (self.lhs, _form_str(self.rhs))


def _form_str(form: Tuple[str, ...]) -> str:
    """Render a sentential form, using epsilon for the empty form."""
    if not form:
        return "ε"
    if all(len(s) == 1 for s in form):
        return "".join(form)
    return " ".join(form)


@dataclass(frozen=True)
class Derivation:
    """A sequence of sentential forms ``S => α1 => α2 => ... => w``."""

    forms: Tuple[Tuple[str, ...], ...]
    rules: Tuple[Rule, ...]

    def __len__(self) -> int:
        """Count rule applications in the derivation."""
        return len(self.rules)

    def word(self) -> str:
        """Return the last sentential form (the derived word).

        Complexity
        ----------
        O(length of the last form).
        """
        return _form_str(self.forms[-1]) if self.forms[-1] else ""

    def sequence(self) -> str:
        """Return the classical text ``S => aS => aab``.

        Complexity
        ----------
        O(total length of the forms).
        """
        return " => ".join(_form_str(f) for f in self.forms)

    def __str__(self) -> str:
        """Display the successive sentential forms."""
        return self.sequence()


@dataclass(frozen=True)
class ParseTree:
    """Derivation tree.

    A *terminal* node is a leaf.  A non-terminal node stores the rule applied
    to it; when that rule is ``A -> ε`` the node simply has no child.
    """

    symbol: str
    children: Tuple["ParseTree", ...] = ()
    terminal: bool = False
    rule: Optional[Rule] = None

    # --- measures ---------------------------------------------------------
    def tokens(self) -> Tuple[str, ...]:
        """Return the *yield* of the tree: its terminal leaves, left to right.

        Complexity
        ----------
        O(size of the tree).
        """
        if self.terminal:
            return (self.symbol,)
        out: Tuple[str, ...] = ()
        for child in self.children:
            out += child.tokens()
        return out

    def word(self) -> str:
        """Return the derived word as a string.

        Complexity
        ----------
        O(size of the tree).
        """
        tokens = self.tokens()
        return "".join(tokens) if all(len(t) <= 1 for t in tokens) else " ".join(tokens)

    def height(self) -> int:
        """Return the number of edges of the longest root-to-leaf path.

        Complexity
        ----------
        O(size of the tree).
        """
        return 0 if not self.children else 1 + max(c.height() for c in self.children)

    def size(self) -> int:
        """Return the number of nodes.

        Complexity
        ----------
        O(size of the tree).
        """
        return 1 + sum(c.size() for c in self.children)

    # --- derivations ------------------------------------------------------
    def _derive(self, leftmost: bool) -> Derivation:
        """Expand the leftmost or rightmost open node at each step."""
        current: List[ParseTree] = [self]
        forms = [(self.symbol,)]
        rules: List[Rule] = []
        while True:
            open_nodes = [i for i, t in enumerate(current) if not t.terminal]
            if not open_nodes:
                break
            i = open_nodes[0] if leftmost else open_nodes[-1]
            node = current[i]
            current = current[:i] + list(node.children) + current[i + 1:]
            rules.append(node.rule)  # type: ignore[arg-type]
            forms.append(tuple(t.symbol for t in current))
        return Derivation(tuple(forms), tuple(rules))

    def leftmost_derivation(self) -> Derivation:
        """Derivation that always rewrites the leftmost non-terminal.

        Complexity
        ----------
        O(size^2) in this simple version.
        """
        return self._derive(True)

    def rightmost_derivation(self) -> Derivation:
        """Derivation that always rewrites the rightmost non-terminal.

        Complexity
        ----------
        O(size^2) in this simple version.
        """
        return self._derive(False)

    def sequence(self) -> str:
        """Leftmost derivation as text, e.g. ``0 => a1 => aa2 => aaa0 => aaa``.

        Complexity
        ----------
        O(size^2).
        """
        return self.leftmost_derivation().sequence()

    # --- rendering ----------------------------------------------------------
    def to_bracket(self) -> str:
        """Return the labelled-bracket form ``[S [a] [S [b]]]``.

        Complexity
        ----------
        O(size of the tree).
        """
        if self.terminal:
            return "[%s]" % self.symbol
        inside = " ".join(c.to_bracket() for c in self.children) if self.children else "[ε]"
        return "[%s %s]" % (self.symbol, inside)

    def draw(self) -> str:
        """Return an ASCII drawing of the tree.

        Complexity
        ----------
        O(size of the tree).
        """
        lines = [self.symbol]

        def walk(node: "ParseTree", prefix: str) -> None:
            kids = list(node.children) if node.children else (
                [] if node.terminal else [ParseTree("ε", terminal=True)])
            for i, kid in enumerate(kids):
                last = i == len(kids) - 1
                lines.append(prefix + ("└── " if last else "├── ") + kid.symbol)
                walk(kid, prefix + ("    " if last else "│   "))

        walk(self, "")
        return "\n".join(lines)

    def __str__(self) -> str:
        """Display the tree using its plain-text drawing."""
        return self.draw()

    def to_dot(self) -> str:
        """Return the Graphviz DOT source of the tree.

        Complexity
        ----------
        O(size of the tree).
        """
        lines = ["digraph tree {", "  node [shape=plaintext];"]
        counter = [0]

        def walk(node: "ParseTree") -> str:
            name = "n%d" % counter[0]
            counter[0] += 1
            label = node.symbol.replace('"', '\\"')
            shape = "box" if node.terminal else "ellipse"
            lines.append('  %s [label="%s" shape=%s];' % (name, label, shape))
            kids = list(node.children) if node.children else (
                [] if node.terminal else [ParseTree("ε", terminal=True)])
            for kid in kids:
                lines.append("  %s -> %s;" % (name, walk(kid)))
            return name

        walk(self)
        lines.append("}")
        return "\n".join(lines)

    def to_svg(self) -> str:
        """Return a standalone SVG drawing (Graphviz is *not* required).

        Complexity
        ----------
        O(size of the tree).
        """
        positions = {}
        nodes = []
        counter = [0]
        leaf_index = [0]

        def layout(node: "ParseTree", depth: int) -> int:
            ident = counter[0]
            counter[0] += 1
            kids = list(node.children) if node.children else (
                [] if node.terminal else [ParseTree("ε", terminal=True)])
            kid_ids = [layout(k, depth + 1) for k in kids]
            if kid_ids:
                x = sum(positions[k][0] for k in kid_ids) / len(kid_ids)
            else:
                x = leaf_index[0] * 54 + 40
                leaf_index[0] += 1
            positions[ident] = (x, depth * 64 + 30)
            nodes.append((ident, node, kid_ids))
            return ident

        layout(self, 0)
        width = max(x for x, _ in positions.values()) + 40
        height = max(y for _, y in positions.values()) + 30
        out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
               'font-family="sans-serif" font-size="15">' % (width, height)]
        for ident, node, kid_ids in nodes:
            x, y = positions[ident]
            for k in kid_ids:
                kx, ky = positions[k]
                out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#555"/>'
                           % (x, y + 12, kx, ky - 12))
        for ident, node, _ in nodes:
            x, y = positions[ident]
            fill = "#e8f0fe" if not node.terminal else "#fff6d6"
            out.append('<rect x="%.1f" y="%.1f" width="30" height="24" rx="%d" fill="%s" '
                       'stroke="#555"/>' % (x - 15, y - 12, 12 if not node.terminal else 3, fill))
            out.append('<text x="%.1f" y="%.1f" text-anchor="middle">%s</text>'
                       % (x, y + 5, html.escape(node.symbol)))
        out.append("</svg>")
        return "\n".join(out)

    def draw_to_file(self, path: str, prog: str = "dot") -> str:
        """Render with Graphviz to ``path`` (format from the extension); fall back to SVG.

        Complexity
        ----------
        O(size of the tree) plus the Graphviz layout.
        """
        if path.endswith(".svg") and shutil.which(prog) is None:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(self.to_svg())
            return path
        fmt = path.rsplit(".", 1)[-1]
        subprocess.run([prog, "-T" + fmt, "-o", path], input=self.to_dot().encode(),
                       check=True)
        return path
