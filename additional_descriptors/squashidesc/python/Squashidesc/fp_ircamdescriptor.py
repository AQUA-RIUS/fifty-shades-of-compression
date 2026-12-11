"""
IRCAM audio descriptors (loudness/MFCC/spectral-shape family: ARR, CHR,
LDN, MFC, NRG, PCN, PDE, PKU, POE, PRO, PSD, PSK, PSL, PSP, PTR, PVA, RSL,
SCM, SCN, SDE, SFM, SHA, SKU, SPR, SRO, SSK, SSL, SSP, SVA, ZCR, over
several analysis windows: 1WMN/1WSD/1MDO/1SDO), as computed in the
original dataset's reference ``data/desc.csv``.

This Python code is NOT a functional translation: it depends on IRCAM's
proprietary ``C_ircamdescriptor`` Matlab class (an internal audio
feature-extraction toolbox), which is not available in, and has no public
Python equivalent in, this repository. The function below is kept only as
a literal (commented-out) translation of the original Matlab body for
documentation purposes; calling it always raises ``NotImplementedError``.
Consequently, the ``ircamdesc_*`` columns of the original ``desc.csv`` are
NOT computed by this Python port (see ``f_compute_all_desc.py``).

Matlab source: ``matlab/lib/fp_IRCAMDescriptor.m``.

Matlab author: Rémi Mignot, IRCAM, 2026.
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.

This file is part of Squashidesc module, 
supported by the AQUA-RIUS project (ANR-22-CE23-0022).
"""

from typing import Any, Dict, Optional
import numpy as np


# -------------------------------------------------------------------------
# Main function: 
def fp_ircamdescriptor(
    y_v: np.ndarray, sr_hz: float, desc_s: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    desc_s = fp_ircamdescriptor(y_v, sr_hz, desc_s=None)

    Get the IRCAM descriptors...

    Not implemented: see the module docstring above.
    """
    raise NotImplementedError(
        "fp_ircamdescriptor requires IRCAM's proprietary C_ircamdescriptor "
        "Matlab toolbox, which is not available here; the ircamdesc_* "
        "descriptors are intentionally not computed by this Python port "
        "(see f_compute_all_desc.py)."
    )

    # --- Below: literal translation of the original Matlab body, kept for
    # reference only (unreachable, since the toolbox is unavailable) ---
    #
    # if desc_s is None:
    #     desc_s = {}
    #
    # signal_s.signal_v      = y_v
    # signal_s.sampleRate_hz = sr_hz
    # persistent idesc_o
    # if isempty( idesc_o ):
    #     idesc_o = C_ircamdescriptor()
    # data_o = idesc_o.M_call( signal_s )
    # idesc_o.M_clean()
    #
    # n_desc = length( data_o.featDimName_c )
    # for idesc in range(n_desc):
    #     ircamdesc_name_k = data_o.featDimName_c[idesc]
    #     newdesc_name_k   = 'ircamdesc_' + ircamdesc_name_k
    #     desc_s[newdesc_name_k] = data_o.feat_m[idesc]
    #
    # return desc_s
