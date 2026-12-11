"""
Re-implementations / wrappers of external Matlab functions (shadoks, farou,
bourache, ...) used by Squashidesc.

Author: Rémi Mignot, IRCAM, 2026.
"""

from .p_util_core import adddeffield, f_wavread
from .p_util_disp import f_playsound
from .f_filterplus import f_filterplus
from .f_optwind import f_optwind_hann
from .f_minphi import f_minphi
from .f_stdarma import f_stdarma_prony
from .f_stft import f_getstftdata, f_stft
