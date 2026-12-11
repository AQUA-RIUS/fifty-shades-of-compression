"""
Computation of ALL the descriptors for a (x, y) signal pair: standard
level-based descriptors on y, spectral-envelope-correction filter
estimation (via f_correct), squashiness descriptors, and filter-based
descriptors.

This Python code is a translation of the original Matlab code.
The translation has been performed by Claude Sonnet 5 (AI assistant),
with the supervision of the initial author.
Matlab source: ``matlab/lib/f_COMPUTE_ALL_DESC.m``.

Matlab author: Rémi Mignot, IRCAM, 2026.
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.

This file is part of Squashidesc module, 
supported by the AQUA-RIUS project (ANR-22-CE23-0022).
"""

from typing import Any, Dict
import numpy as np
import Squashidesc as squash


# -------------------------------------------------------------------------
# Main function: 
def f_COMPUTE_ALL_DESC(x_v: np.ndarray, y_v: np.ndarray, sr_hz: float) -> Dict[str, Any]:
    """
    out = f_compute_all_desc(x_v, y_v, sr_hz)

    Computation ALL the descriptors.
    """
    desc_s: Dict[str, Any] = {}

    # ============================================================================
    # Standard descriptor
    desc_s = squash.f_cmpt_std_desc(y_v, sr_hz, desc_s)

    # ============================================================================
    # Correction of the signals (1st samples, fitering and time synchronisation)
    xc_v, yc_v, _, filter_s = squash.f_correct(x_v, y_v, sr_hz, None, False)

    # ============================================================================
    # Squashiness, residuals, etc.
    desc_s = squash.f_SQUASHINESS(xc_v, yc_v, sr_hz, desc_s)

    # ============================================================================
    # Additional descriptors on the filter (spectral envelope comparison)
    desc_s = squash.fp_filterdesc(x_v, filter_s, desc_s)

    # ============================================================================
    # IRCAM Descriptors
    # Not computed: requires IRCAM's proprietary C_ircamdescriptor toolbox,
    # unavailable in this repository (see fp_ircamdescriptor.py).
    # desc_s = fp_ircamdescriptor( y_v, sr_hz, desc_s )

    # Out...
    out = desc_s
    return out
