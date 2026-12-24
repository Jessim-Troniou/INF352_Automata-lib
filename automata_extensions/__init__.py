"""automata_extensions — educational extension of automata-lib (9.2.0), by inheritance + mixins.

    from automata_extensions.fa import ExtendedDFA
    d = ExtendedDFA(...)
    d.trim().minimize().to_regex()

The original library is never modified.
"""
from .equations import EquationSystem, arden  # noqa: F401
from .fa import (ExtendedDFA, ExtendedFA, ExtendedGNFA, ExtendedNFA,  # noqa: F401
                 GeneralizedAutomaton)
from .grammar import Grammar, ParseTree  # noqa: F401
from .regex import Regex, parse_regex  # noqa: F401

__version__ = "1.0.0"
