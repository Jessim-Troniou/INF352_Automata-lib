"""ExtendedFA: every algorithm that only needs the graph of an automaton lives here.

The class is assembled from mixins and inherits from ``automata.fa.fa.FA``; nothing
in automata-lib is modified.  DFA, NFA and GNFA then only provide three hooks
(``_edges``, ``_initial``, ``_finals``) and a ``_restrict`` method.
"""
from __future__ import annotations

from automata.fa.fa import FA

from .fa_mixins import AnalyseMixin, ConversionMixin, GrammarMixin, VisualisationMixin


class ExtendedFA(AnalyseMixin, ConversionMixin, GrammarMixin, VisualisationMixin, FA):
    """Common extension of DFA, NFA and GNFA (no ``__slots__`` on purpose: see README)."""
