"""Mixins specific to DFAs."""
from .complement import ComplementMixin
from .completeness import CompletenessMixin
from .minimization import MinimizationMixin
from .prefix import PrefixMixin
from .product import ProductMixin
from .quotient_dfa import DFAQuotientMixin
from .residual import ResidualMixin
from .syntactic_monoid import SyntacticMonoid, SyntacticMonoidMixin

__all__ = ["CompletenessMixin", "ComplementMixin", "MinimizationMixin", "ProductMixin",
           "SyntacticMonoidMixin", "SyntacticMonoid", "ResidualMixin", "PrefixMixin",
           "DFAQuotientMixin"]
