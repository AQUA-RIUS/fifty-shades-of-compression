"""
Compute the minimum-phase complex spectrum (and from it, the minimum-
phase impulse response) corresponding to a given magnitude spectrum,
using the cepstral method, see Oppenheim & Schafer, "Discrete-Time Signal
Processing", sec. 13.5.2.

This Python code is a translation of an original Matlab code.
The translation has been performed by Claude Sonnet 5 (AI assistant),
with the supervision of the initial author.

The source of the ported algorithm is the Matlab library "farou".
Source function: ``farou.signal.f_minphi``.

The original Matlab code of "farou" is not redistributed with
Squashidesc; please contact its author if access to it is needed.
Only the options actually used by Squashidesc have been translated to
Python.

Matlab author: Rémi Mignot, (Aalto University, 2013; IRCAM, 2025).
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.
"""

from typing import Union

import numpy as np


def f_minphi(Habs_v: np.ndarray, flag: int = 0) -> np.ndarray:
    """
    Hphi_v = f_minphi(Habs_v, flag=0)

    Computation of the phasis for a Minimal Phase system (cepstral method),
    see Oppenheim & Schafer, "Discrete-Time Signal Processing", sec. 13.5.2.

    - Habs_v: 1-D magnitude spectrum, frequencies uniformly spaced and
      sorted.
    - flag:
        0: bilateral spectrum (default),
        1: unilateral spectrum with an odd original (full) spectrum length,
        2: unilateral spectrum with an even original (full) spectrum length,
        M: the length of the original (full) spectrum.

    Only 1-D input is supported (matrix / multi-column input from the
    original Matlab function is not needed by Squashidesc).
    """
    Habs_v = np.asarray(Habs_v, dtype=np.complex128).ravel()

    # Bilateral or unilateral:
    N = Habs_v.shape[0]
    if flag == 0:  # Habs_v: bilateral spectrum
        M = N
    elif flag == 1:  # Habs_v: unilateral spectrum, with odd full spectrum
        M = 2 * N - 1
    elif flag == 2:  # Habs_v: unilateral spectrum, with even full spectrum
        M = 2 * (N - 1)
    else:
        M = flag
        valid = [N, 2 * N - 1, 2 * (N - 1)]
        if M not in valid:
            raise ValueError('"flag" is incompatible with the length of "Habs_v"')
        flag = valid.index(M)  # 0, 1 or 2 ?

    # Recover the bilateral spectrum, if unilateral:
    if flag == 1:  # odd M, Nyquist not coded, the last bin is duplicated
        Habs_v = np.concatenate([Habs_v, Habs_v[-1:0:-1]])
    elif flag == 2:  # even M, the last bin is for Nyquist: not duplicated
        Habs_v = np.concatenate([Habs_v, Habs_v[-2:0:-1]])

    # ------------------------------------------------------------
    # Associated Real Cepstrum -> for a minimal phase system
    m    = M // 2 + 1
    Cr_v = np.real(np.fft.ifft(np.log(np.abs(Habs_v))))
    Cp_v = np.concatenate([[Cr_v[0]], 2 * Cr_v[1:m]])

    # If M is even, the Nyquist sample must be taken once, not twice...
    if M % 2 == 0:
        Cp_v[-1] = Cp_v[-1] / 2

    # Computation of the freq. resp. from the cepstrum
    Hphi_v = np.exp(np.fft.fft(Cp_v, n=M))
    # ------------------------------------------------------------

    # Recover the unilateral spectrum if needed
    if flag:
        Hphi_v = Hphi_v[:N]

    return Hphi_v
