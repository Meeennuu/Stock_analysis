# This file marks 'agents' as a Python package
from agents.data_agent import d_a

from .data_agent import d_a
from .news_agent import n_a
from .recommend_agent import r_a

__all__ = ["d_a", "n_a", "r_a"]
