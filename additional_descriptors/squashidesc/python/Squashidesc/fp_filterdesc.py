"""
Descriptor on the spectral envelope correction filter estimated by
f_correct()/fp_cncl_filter(): how much energy is removed by filtering x
with it, relative to x's own energy.

This Python code is a translation of the original Matlab code.
The translation has been performed by Claude Sonnet 5 (AI assistant),
with the supervision of the initial author.
Matlab source: ``matlab/lib/fp_filterdesc.m``.

Matlab author: Rémi Mignot, IRCAM, 2026.
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.

This file is part of Squashidesc module, 
supported by the AQUA-RIUS project (ANR-22-CE23-0022).
"""

from typing import Any, Dict, Optional
from scipy import signal as scp_sig
import numpy as np
# NOTE: can't do `from . import fp_cncl_filter as squash_flt` here, because
# fp_cncl_filter.py's own function and submodule share the same name
# "fp_cncl_filter": Squashidesc/__init__.py re-exports the function under
# that name, which overwrites the `Squashidesc.fp_cncl_filter` PACKAGE
# ATTRIBUTE that would otherwise point to the submodule - so that import
# would resolve to the FUNCTION, not the submodule, and `squash_flt.FilterS`
# would fail. importlib.import_module looks the submodule up directly in
# ``sys.modules`` by its full dotted name, independent of that attribute
# shadowing, so it still gets the actual submodule and keeps the usual
# qualified-attribute style (``squash_flt.FilterS``).
import importlib
squash_flt = importlib.import_module(".fp_cncl_filter", __package__)


# -------------------------------------------------------------------------
# Main function: 
def fp_filterdesc(
    x_v: np.ndarray, 
    filter_s: squash_flt.FilterS,  # type: ignore
    desc_s: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    desc_s = fp_filterdesc(x_v, filter_s, desc_s=None)

    Descriptor on the filter.
    """
    if desc_s is None:
        desc_s = {}

    # Filtering of x:
    xh_v = scp_sig.lfilter(filter_s.b_v, filter_s.a_v, x_v)

    def fh_rmse(x: np.ndarray) -> float:
        return np.sqrt(np.mean(x ** 2))

    # Normalisation to remove the "global" gain.
    xh_v = xh_v / fh_rmse(xh_v) * fh_rmse(x_v)

    hrmse_db = 20 * np.log10(np.abs(fh_rmse(x_v - xh_v) / fh_rmse(x_v)))
    desc_s["h_rmse_db"] = hrmse_db

    # mel_v = F_melScale( filter_s.fhz_v )
    #
    # H = filter_s.Habs_v(:)
    # H = H / ( mean( H ) )
    # f = mel_v(:)
    #
    # W   = sum(H)
    # Hmu_mel       = sum(H .* f) / W
    # Hsigma2_mel   = sum(H .* (f - Hmu_mel).^2) / W
    # Hsigma_mel    = sqrt(Hsigma2_mel)
    # Hskew_mel     = sum(H .* (f - Hmu_mel).^3) / (W * Hsigma_mel^3)
    # Hkurt_mel     = sum(H .* (f - Hmu_mel).^4) / (W * Hsigma_mel^4)
    #
    # n_bands = 4
    # dmel    = max( mel_v ) / (n_bands)
    # lim_v   = 0:dmel:max( mel_v )
    # for ib = 1:n_bands
    #   desc_s.( sprintf( 'H_sband_%i_db', ib ) ) = ...
    #     db( sqrt( mean( H( mel_v>=lim_v(ib) & mel_v<lim_v(ib+1) ).^2 ) ) )
    # end
    #
    # m     = mel_v'
    # H_u   = interp1(m, (H), linspace(m(1), m(end), numel(m)))
    # Hsigma_db = ( std(H_u) )
    #
    # thetas_v  = pi* mel_v / max(mel_v)
    # Hmfcc_v   = mfcc( H, thetas_v )
    #
    # desc_s.H_std_a    = Hsigma_db
    # desc_s.H_mu_mel   = Hmu_mel
    # desc_s.H_std_mel  = Hsigma_mel
    # desc_s.H_skew_mel = Hskew_mel
    # desc_s.H_kurt_mel = Hkurt_mel

    return desc_s
