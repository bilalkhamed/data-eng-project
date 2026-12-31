"""Side panel with everything we know about one country.

panel.py has the frame. header.py and one file per tab fill it in, and compare.py
replaces them while two countries are compared.
"""
from .compare import compare_view
from .panel import TABS, country_panel, panel_header

__all__ = ['TABS', 'compare_view', 'country_panel', 'panel_header']
