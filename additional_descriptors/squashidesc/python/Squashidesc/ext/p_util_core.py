"""
Small struct/parameter helper and wav-file reading utility, needed to
load the dataset's sound files and to fill in default plugin parameters -
used by ``p_util_core.py`` (and by ``s_preparedesc.py`` transitively), as
well as by other computation modules (``f_compress.py``, ``f_decomp.py``,
``fp_filteropt.py``). No corresponding Matlab source in this repository.

This Python function mirrors the role of the undisclosed
`bourache`/`beealt` (adddeffield) and `shadoks` (f_wavread) helpers used
elsewhere in the original Matlab codebase; it is an independent
reimplementation of the expected behavior, not a line-by-line port.

Matlab author: Rémi Mignot, (Aalto University, 2013-2014; IRCAM, 2015, 2021).
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.
"""

import warnings
from pathlib import Path
from typing import Any, Dict, Optional, Tuple, Union

import numpy as np
from scipy.io import wavfile


def adddeffield(params: Optional[Dict[str, Any]], defaults: Dict[str, Any]) -> Dict[str, Any]:
    """
    Equivalent of ``bourache.f_adddeffield`` (and ``beealt_adddeffield``
    applied field by field): fill in the fields missing from ``params``
    with the values from ``defaults``, without overwriting existing fields.
    """
    out = dict(params) if params else {}
    for key, value in defaults.items():
        out.setdefault(key, value)
    return out


def f_wavread(path: Union[str, Path]) -> Tuple[np.ndarray, int]:
    """
    x_v, sr_hz = f_wavread(path)

    Read a wav file. Returns a (n_samples, n_channels) float64 array with
    samples normalized to [-1, 1] (like Matlab's wav reader), and the sample
    rate in Hz. Mirrors the "just read the file" role of shadoks.f_wavread.
    """
    with warnings.catch_warnings():
        # Some wav files carry extra non-data chunks (e.g. LIST/metadata)
        # that scipy doesn't parse but can safely skip; silence that notice.
        warnings.filterwarnings(
            "ignore", category=wavfile.WavFileWarning, message="Chunk .non-data. not understood"
        )
        sr_hz, x = wavfile.read(str(path))

    if np.issubdtype(x.dtype, np.integer):
        info = np.iinfo(x.dtype)
        if info.min == 0:
            # unsigned PCM (e.g. 8-bit wav)
            half = (info.max + 1) / 2
            x = (x.astype(np.float64) - half) / half
        else:
            x = x.astype(np.float64) / (info.max + 1)
    else:
        x = x.astype(np.float64)

    if x.ndim == 1:
        x = x[:, None]

    return x, sr_hz
