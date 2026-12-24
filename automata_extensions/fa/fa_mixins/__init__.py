"""Generic mixins: they only use the graph hooks, so they work for DFA, NFA and GNFA."""
from .accessibility import AccessibilityMixin
from .brzozowski import BrzozowskiMixin
from .cycle import CycleMixin
from .determinism import DeterminismMixin
from .epsilon import EpsilonMixin
from .grammar_fa import GrammarMixin
from .graph import GraphMixin
from .isomorphism import IsomorphismMixin
from .language_operations import LanguageOperationsMixin
from .morphism import MorphismMixin
from .quotient_fa import QuotientMixin
from .regex import RegexMixin
from .regex_arden import ArdenMixin
from .regex_optimum import RegexOptimumMixin
from .relations import RelationsMixin
from .reverse import ReverseMixin
from .scc import SCCMixin
from .subautomaton import SubautomatonMixin
from .traversal import TraversalMixin
from .visualisation import VisualisationMixin
from .word import WordMixin


class AnalyseMixin(GraphMixin, AccessibilityMixin, TraversalMixin, CycleMixin, SCCMixin,
                   SubautomatonMixin, WordMixin, DeterminismMixin, EpsilonMixin):
    """Structural analysis: reachability, traversals, cycles, SCC, simulation."""


class ConversionMixin(ReverseMixin, LanguageOperationsMixin, RelationsMixin, IsomorphismMixin,
                      RegexMixin, ArdenMixin, RegexOptimumMixin, BrzozowskiMixin,
                      MorphismMixin, QuotientMixin):
    """Transformations and conversions between representations."""


__all__ = ["AnalyseMixin", "ConversionMixin", "GrammarMixin", "VisualisationMixin"]
