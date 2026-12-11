"""
Generalized FIR filtering function supporting non-causal filters (center
sample anywhere in the filter mask) and configurable boundary conditions
(zero-padding, mirroring, periodic, constant, or "fixend"), used by
fp_filteropt.py for the asymmetric/symmetric gain-smoothing filters.

This Python code is a translation of an original Matlab code.
The translation has been performed by Claude Sonnet 5 (AI assistant),
with the supervision of the initial author.

The source of the ported algorithm is the Matlab library "farou".
Source function: ``farou.filter.f_filterPlus``.

The original Matlab code of "farou" is not redistributed with 
Squashidesc; please contact its author if access to it is needed.
Only the options actually used by Squashidesc have been translated to
Python.

Matlab author: Rémi Mignot, IRCAM, 2022.
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.
"""

from typing import List, Optional, Sequence, Tuple, Union
from scipy import signal as scp_sig
import numpy as np

_VALID_OPTIONS = {"zeros", "mirrorred", "periodic", "constant", "fixend"}


def _check_sigma(sigma: float) -> None:
    if sigma == 0:
        import warnings

        warnings.warn(
            "The chosen filter or the used center is not compatible with "
            "the option fixend.",
            stacklevel=3,
        )


def f_filterplus(
    x_v: np.ndarray,
    B_v: np.ndarray,
    icenter: Union[int, str] = 1,
    option: Union[str, Sequence[str]] = "zeros",
    w_v: Optional[np.ndarray] = None,
) -> np.ndarray:
    """
    y_v = f_filterplus(x_v, B_v, icenter=1, option='zeros', w_v=None)

    Extended filter, for non-causal filtering, and with limit conditions.

    - x_v: (n_samples,) input signal to filter.
    - B_v: (filt_size,) filter mask.
    - icenter: center sample of the filter (1 <= icenter <= filt_size), or
      the string 'center' for automatic centering:
      ``icenter = floor(len(B_v)/2 + 1)``.
    - option: 'zeros' | 'mirrorred' | 'periodic' | 'constant' | 'fixend',
      or a 2-element sequence of such strings for (start, end) options.
    - w_v: optional sample-weighting vector, same size as x_v.

    Default (icenter=1, option='zeros', w_v=None) behaves like
    ``lfilter(B_v, [1], x_v)``.
    """
    x_v = np.asarray(x_v, dtype=np.float64).ravel()
    B_v = np.asarray(B_v, dtype=np.float64).ravel()

    # ------------------------------------------------------------
    # Manage sample weighting:
    phi_v = None
    if w_v is not None:
        w_v = np.asarray(w_v, dtype=np.float64).ravel()
        assert w_v.shape == x_v.shape, "x_v and w_v must have the same size."

        # Normalisation function...
        phi_v = f_filterplus(w_v, B_v, icenter, option)

        # Change the input to take into account of the weighting:
        x_v = x_v * w_v

    # ------------------------------------------------------------
    # Automatic centering of the filter
    if isinstance(icenter, str):
        assert icenter == "center", "If 'icenter' is a string, it must be 'center'."
        ic = int(np.floor(B_v.shape[0] / 2 + 1))
    else:
        ic = int(icenter)

    # Duplication of option if single string:
    if isinstance(option, str):
        option_kc: List[str] = [option, option]
    else:
        option_l = list(option)
        if len(option_l) == 1:
            option_kc = [option_l[0], option_l[0]]
        elif len(option_l) == 2:
            option_kc = option_l
        else:
            raise ValueError("Bad option format, check the help.")

    assert all(o in _VALID_OPTIONS for o in option_kc), (
        f"Unknown option, must be one of {sorted(_VALID_OPTIONS)}."
    )

    # Set the filter size, and the number of coeffs before/after the center.
    filt_size = B_v.shape[0]
    q1 = filt_size - ic  # number of extra samples to prepend
    q2 = ic - 1  # number of extra samples to append
    n = x_v.shape[0]

    # 0-based center index.
    ic0 = ic - 1

    # ------------------------------------------------------------
    # Set the additional samples to prepend:
    if option_kc[0] == "zeros":
        prepend_v = np.zeros(q1)
    elif option_kc[0] == "mirrorred":
        prepend_v = x_v[np.arange(q1, 0, -1)]
    elif option_kc[0] == "periodic":
        prepend_v = x_v[np.arange(n - q1, n)]
    elif option_kc[0] == "constant":
        prepend_v = np.full(q1, x_v[0])
    elif option_kc[0] == "fixend":
        # The prepended samples are given by:
        #   x_v(-q) = x_v(1) + a*(q+1).
        #   -> then the coefficient "a" is choosen s.t. y_v(1) = x_v(1).
        idx_b1 = np.arange(ic0 + 1, ic0 + 1 + q1)  # B_v(ic+(1:q1))
        idx_b2 = np.arange(ic0, ic0 - q2 - 1, -1)  # B_v(ic-(0:q2))
        idx_x2 = np.arange(0, q2 + 1)  # x_v(1:(q2+1))
        a1 = (
            x_v[0]
            - x_v[0] * np.sum(B_v[idx_b1])
            - np.sum(B_v[idx_b2] * x_v[idx_x2])
        )
        s1 = np.sum(B_v[idx_b1] * np.arange(1, q1 + 1))
        _check_sigma(s1)
        prepend_v = x_v[0] + a1 * np.arange(q1, 0, -1) / s1

    # ------------------------------------------------------------
    # Set the additional samples to append:
    if option_kc[1] == "zeros":
        append_v = np.zeros(q2)
    elif option_kc[1] == "mirrorred":
        append_v = x_v[np.arange(n - 2, n - 2 - q2, -1)]
    elif option_kc[1] == "periodic":
        append_v = x_v[np.arange(0, q2)]
    elif option_kc[1] == "constant":
        append_v = np.full(q2, x_v[-1])
    elif option_kc[1] == "fixend":
        idx_b1 = np.arange(ic0, ic0 + q1 + 1)  # B_v(ic+(0:q1))
        idx_x1 = np.arange(n - 1, n - 2 - q1, -1)  # x_v(end-(0:q1))
        idx_b2 = np.arange(ic0 - 1, ic0 - 1 - q2, -1)  # B_v(ic-(1:q2))
        a2 = (
            x_v[-1]
            - np.sum(B_v[idx_b1] * x_v[idx_x1])
            - x_v[-1] * np.sum(B_v[idx_b2])
        )
        s2 = np.sum(B_v[idx_b2] * np.arange(1, q2 + 1))
        _check_sigma(s2)
        append_v = x_v[-1] + a2 * np.arange(1, q2 + 1) / s2

    # ------------------------------------------------------------
    # Manage the filtering:

    # Add samples:
    x_ext = np.concatenate([prepend_v, x_v, append_v])

    # Filtering:
    y_v = scp_sig.lfilter(B_v, [1.0], x_ext)

    # Remove the effect of the additional samples...
    y_v = y_v[filt_size - 1 :]

    # ------------------------------------------------------------
    # Normalisation for the sample weighting:
    if w_v is not None:
        y_v = y_v / phi_v

    return y_v
