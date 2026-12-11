"""
Sound playback utility, display-only (used by ``p_util_disp.py``'s
``fp_keycllbck``/``s_quicktest.py``), with no corresponding Matlab source
in this repository.

This Python function mirrors the role of the undisclosed `shadoks`
(f_playsound) helper used elsewhere in the original Matlab codebase; it is
an independent reimplementation of the expected behavior, not a
line-by-line port.

Matlab author: Rémi Mignot, (Aalto University, 2013-2014; IRCAM, 2015, 2021).
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.
"""

import numpy as np


def f_playsound(x_v: np.ndarray, sr_hz: int) -> None:
    """
    Play back ``x_v`` at ``sr_hz`` (blocking), using ``sounddevice``.
    Mirrors the "just play the sound" role of shadoks.f_playsound.

    The signal is normalized to a peak amplitude of 1 (max(|x_v|) == 1)
    before playback only, so that quiet signals (e.g. residuals) remain
    audible; the input array itself is not modified.
    """
    import sounddevice as sd # type: ignore

    x_v = np.asarray(x_v, dtype=np.float64)
    peak = np.max(np.abs(x_v))
    if peak > 0:
        x_v = x_v / peak

    sd.play(np.asarray(x_v, dtype=np.float64), sr_hz)
    sd.wait()
