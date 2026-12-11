"""
Display-only utilities: descriptor loading/plotting and the interactive
callbacks (click-to-listen, key-to-play, figure focus, advance-key wait)
used by ``s_quicktest.py`` and ``s_explore.py``. None of this is needed by
``s_preparedesc.py`` (descriptor computation and csv/txt writing), see
``p_util_core.py`` for that.

This Python code is a translation of the original Matlab code.
The translation has been performed by Claude Sonnet 5 (AI assistant),
with the supervision of the initial author.
Matlab sources: ``matlab/lib/fp_split_names.m``, ``matlab/lib/f_loaddesc.m``,
``matlab/lib/fp_prepareplot.m``, ``matlab/lib/fp_clckcllbck.m``,
``matlab/lib/fp_keycllbck.m``, ``matlab/lib/fp_plotcmppts.m``, and
``matlab/lib/fp_print_sig.m``. ``set_data_c``/``get_data_c``,
``fp_focus_figure`` and ``fp_wait_advance_key`` have no corresponding
Matlab source (see their docstrings below).

Matlab author: Rémi Mignot, IRCAM, 2026.
Acknowledgment: thank you chatGPT.
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.

This file is part of Squashidesc module, 
supported by the AQUA-RIUS project (ANR-22-CE23-0022).
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

import Squashidesc as squash
from . import ext as squash_x
from . import p_util_core as squash_ucore


@dataclass
class NamesS:
    """Equivalent of the Matlab ``names_s`` structure."""
    cmp_name_k: str
    snd_name_k: str
    gen_num:    int


def fp_split_names(file_relpath_k: str) -> NamesS:
    """
    names_s = fp_split_names(file_relpath_k)

    From the file (relative) path, split the names.

    Example:
        >> fp_split_names('./generated-raw/drumloop/bxmasterdeskc_56_drumloop.wav')
    """
    # Split: the path, and the filename
    split_path_c = file_relpath_k.split("/")
    split_name_c = split_path_c[3].split("_")

    cmp_name_k = split_name_c[0]
    snd_name_k = Path(split_name_c[2]).stem
    gen_num    = int(split_name_c[1])

    assert snd_name_k == split_path_c[2]

    return NamesS(cmp_name_k=cmp_name_k, snd_name_k=snd_name_k, gen_num=gen_num)


def f_loaddesc(csv_file_k: Union[str, Path]) -> Dict[str, Dict[str, Any]]:
    """
    desc_mp = f_loaddesc(csv_file_k)

    Load pre-computed descriptors from a ``desc.csv`` file (as written by
    ``s_preparedesc.py`` / ``s_preparedesc.m``), and group them by original
    sound name, ready for ``fp_prepareplot`` / ``s_explore.py``.

    Remark: unlike the Matlab version (which reads the csv field by field
    via ``F_readCSV`` into a ``containers.Map``), this reads the whole file
    at once with pandas, then groups the rows by original sound name
    (``desc_mp[snd_name_k]``, a dict of numpy arrays, mirroring Matlab's
    ``desc_s`` structure of arrays).
    """
    # Load CSV
    df = pd.read_csv(csv_file_k, skipinitialspace=True)
    df.columns = [c.strip() for c in df.columns]
    df["Filename"] = df["Filename"].str.strip()

    csv_key_kc = [c for c in df.columns if c != "Filename"]
    for desk_k in csv_key_kc:
        df[desk_k] = pd.to_numeric(df[desk_k], errors="coerce")

    # Drop the originals (only the generated files are grouped by sound)
    gen_df = df[~df["Filename"].str.startswith("./originals")].copy()

    # Get the name (snd, gen_num, ...) from the filename.
    names_sv       = gen_df["Filename"].map(fp_split_names)
    gen_df["snd_name_k"] = [names_s.snd_name_k for names_s in names_sv]
    gen_df["gen_num"]    = [names_s.gen_num for names_s in names_sv]

    # ------------------------------------------------------------
    # Build the output mapping (original name -> desc_s), sound by sound.
    desc_mp: Dict[str, Dict[str, Any]] = {}
    for snd_name_k, snd_df in gen_df.groupby("snd_name_k", sort=False):
        desc_s: Dict[str, Any] = {
            "Filename": snd_df["Filename"].tolist(),
            "gen_num":  snd_df["gen_num"].to_numpy(),
        }
        for desk_k in csv_key_kc:
            desc_s[desk_k] = snd_df[desk_k].to_numpy()

        desc_mp[snd_name_k] = desc_s

    return desc_mp


def f_get_comp_name_imap_d() -> Dict[int, str]:
    """
    comp_name_imap_d = f_get_comp_name_imap_d()

    Get the compressor name for each plugnum (1-based), same numbering as
    ``s_preparedesc.py`` (sorted compressor names mapped via ``fp_domap``).
    """
    _, gener_list_sv = squash_ucore.f_getall()
    comp_kc = sorted(set(gener_s.compressor_k for gener_s in gener_list_sv))
    comp_d  = squash_ucore.fp_domap(comp_kc)
    return {ik: comp_name_k for comp_name_k, ik in comp_d.items()}


@dataclass
class PltDataS:
    """Equivalent of the Matlab ``plt_data_s`` structure."""
    x_v:       np.ndarray
    y_v:       np.ndarray
    z_v:       np.ndarray
    ic_v:      np.ndarray
    gen_num:   np.ndarray
    cmap_m:    np.ndarray
    mark_kc:   List[str]
    Filename:  List[str]
    choice_k:  str


def fp_prepareplot(x_desc_name_k: str, y_desc_name_k: str, desc_s: Dict[str, Any], choice_k: str) -> PltDataS:
    """
    plt_data_s = fp_prepareplot(x_desc_name_k, y_desc_name_k, desc_s, choice_k)

    Prepare the data needed to plot the descriptor scatter ala CataRT:
    colors and markers per compressor, +-Inf-corrected x/y vectors, etc.
    """
    x_v = desc_s[x_desc_name_k]
    y_v = desc_s[y_desc_name_k]

    z_v  = np.random.rand(*np.shape(x_v))
    ic_v = desc_s["plugnum"]

    n_comp  = int(np.max(ic_v))
    cmap_m  = plt.get_cmap("hsv")(np.linspace(0, 1, n_comp, endpoint=False))[:, :3]  # ou jet(24)
    L_v     = 0.2126 * cmap_m[:, 0] + 0.7152 * cmap_m[:, 1] + 0.0722 * cmap_m[:, 2]
    scale_v = (np.min(L_v) / 1.1 / L_v) ** (1 / 12)
    cmap_m  = cmap_m * scale_v[:, None]

    mark_kc = ["o", "s", "d", "^", "v"]  # '>','<'
    n_rep   = int(np.ceil(n_comp / len(mark_kc)))
    mark_kc = (mark_kc * n_rep)[:n_comp]

    seed    = 141
    rng     = np.random.default_rng(seed)
    perm_v  = rng.permutation(n_comp)
    mark_kc = [mark_kc[i] for i in perm_v]
    cmap_m  = cmap_m[perm_v, :]

    def _fp_correct_vec(x_v: np.ndarray) -> np.ndarray:
        """ correct +-Inf values, so they can be plotted """
        x_v   = np.array(x_v, dtype=np.float64, copy=True)
        mini  = np.min(x_v[x_v > -np.inf])
        maxi  = np.max(x_v[x_v <  np.inf])  # !!! np.min 
        delta = maxi - mini
        x_v[x_v == -np.inf] = mini - delta / 4
        x_v[x_v ==  np.inf] = maxi + delta / 4
        return x_v

    x_v = _fp_correct_vec(x_v)
    y_v = _fp_correct_vec(y_v)

    return PltDataS(
        x_v=x_v,
        y_v=y_v,
        z_v=z_v,
        ic_v=ic_v,
        gen_num=desc_s["gen_num"],
        cmap_m=cmap_m,
        mark_kc=mark_kc,
        Filename=desc_s["Filename"],
        choice_k=choice_k,
    )


# In-process store standing in for Matlab's setappdata(0, 'data_c', ...) /
# getappdata(0, 'data_c'), to pass the last-clicked signals from
# fp_clckcllbck to fp_keycllbck. No corresponding Matlab source.
_data_store: Dict[str, Any] = {}


def set_data_c(data_c: Dict[str, Any]) -> None:
    """Store the last-clicked signals (equivalent of ``setappdata(0, 'data_c', data_c)``)."""
    _data_store["data_c"] = data_c


def get_data_c() -> Optional[Dict[str, Any]]:
    """Retrieve the last-clicked signals (equivalent of ``getappdata(0, 'data_c')``)."""
    return _data_store.get("data_c")


def fp_focus_figure(fignum: int) -> None:
    """
    fp_focus_figure(fignum)

    Make figure ``fignum`` the current pyplot figure AND bring its window
    to the front / give it keyboard focus (best-effort, backend-dependent:
    Qt and Tk backends are handled, others silently do nothing extra).

    No corresponding Matlab source: Matlab's ``figure(n)`` command already
    both selects AND raises/focuses the figure window; matplotlib's
    ``plt.figure(n)`` only changes pyplot's "current figure" bookkeeping, it
    does not reliably raise/focus the actual GUI window on all backends -
    this is an independent helper filling that gap.
    """
    if not plt.fignum_exists(fignum):
        return

    fig = plt.figure(fignum)
    manager = getattr(fig.canvas, "manager", None)
    window = getattr(manager, "window", None) if manager is not None else None
    if window is None:
        return

    # Qt (qtagg/qt5agg): raise_() + activateWindow()
    # Tk (tkagg): lift() + focus_force()
    for method_k in ("raise_", "activateWindow", "lift", "focus_force"):
        method = getattr(window, method_k, None)
        if method is not None:
            method()


_ADVANCE_KEYS = (" ", "space", "enter", "return")


def fp_wait_advance_key(fig) -> None:
    """
    fp_wait_advance_key(fig)

    Block (pumping the GUI event loop) until Space or Enter is pressed in
    ``fig``. Other key presses and mouse clicks are left to whatever
    callbacks are already connected to the figure (e.g. fp_keycllbck,
    fp_clckcllbck) and do NOT make this function return.

    No corresponding Matlab source: Matlab's ``pause()`` + the figure's
    ``KeyPressFcn`` genuinely waits for ANY key (see ``fp_keycllbck.m``);
    this Python port deliberately narrows "any key" to Space/Enter only,
    per the user's request, since Python's analog
    (``plt.waitforbuttonpress()``) returns on any key press OR mouse click,
    which would otherwise also advance the focus loop when the user clicks
    a point or plays a sound.
    """
    def on_key(event):
        if event.key in _ADVANCE_KEYS:
            fig.canvas.stop_event_loop()

    cid = fig.canvas.mpl_connect("key_press_event", on_key)
    try:
        plt.show(block=False)
        fig.canvas.flush_events()
        fig.canvas.start_event_loop(timeout=-1)
    finally:
        fig.canvas.mpl_disconnect(cid)


def fp_print_sig(
    x_v: np.ndarray,
    y_v: np.ndarray,
    xg_v: np.ndarray,
    g_v: np.ndarray,
    ggold_v: np.ndarray,
    sr_hz: float,
    fignum: int = 1,
    title_k: Optional[str] = None,
) -> None:
    """
    Plot the predicted vs. generated gain/signal and the residual error,
    for visual inspection (display only, not required to be faithful to
    the original Matlab plotting code).

    Plots on whichever figure is current (Matlab's `clf` on the current
    figure); ``fignum`` picks the figure to reuse/create (defaults to 1,
    as used by s_quicktest.py; s_explore.py passes 2, keeping its own
    figure 1 free for the descriptor scatter plot). ``title_k``, if given,
    is set as the figure's suptitle (e.g. the clicked file name, in
    s_explore.py).
    """
    t_ms_v = np.arange(x_v.shape[0]) / sr_hz * 1000
    xlim_v = (0, t_ms_v[-1])

    # Reuse the figure (like Matlab's `clf` on the current figure) instead
    # of creating a new figure window every call. Only pass figsize when
    # the figure doesn't exist yet, so that resizing/moving the window by
    # hand is preserved across calls (and no spurious warning is raised).
    if plt.fignum_exists(fignum):
        fig = plt.figure(fignum)
        fig.clf()
        axes = fig.subplots(3, 1, sharex=True)
    else:
        fig, axes = plt.subplots(3, 1, sharex=True, figsize=(10, 8), num=fignum)

    # Gain
    ax = axes[0]
    legend = []
    if not np.all(np.isnan(ggold_v)) and np.any(ggold_v != 1):
        ax.plot(t_ms_v, 20 * np.log10(np.abs(ggold_v)), "b", linewidth=1)
        legend.append("Generated")
    ax.plot(t_ms_v, 20 * np.log10(np.abs(g_v)), "r")
    legend.append("Predicted")
    ax.set_xlim(xlim_v)
    ax.set_title("Gain")
    ax.legend(legend)
    ax.grid(True)

    # Signal
    ax = axes[1]
    ax.plot(t_ms_v, x_v, "-", linewidth=0.5, color=(0.75, 0.75, 0.75))
    ax.plot(t_ms_v, y_v, "b", linewidth=2)
    ax.plot(t_ms_v, xg_v, "r-.", linewidth=0.5)
    ax.set_xlim(xlim_v)
    ylim_v = ax.get_ylim()
    ax.set_title("Signal")
    ax.legend(["Original", "Generated", "Predicted"])
    ax.grid(True)

    # Residual
    r_v = y_v - xg_v
    ax = axes[2]
    ax.plot(t_ms_v, r_v, "k")
    ax.set_xlim(xlim_v)
    ax.set_ylim(ylim_v)
    ax.set_title("Residual")
    ax.grid(True)

    err = 20 * np.log10(np.sqrt(np.sum((xg_v - y_v) ** 2) / np.sum(y_v ** 2)))
    ax.legend([f"RMS error: {err:.3g} (db)"])

    if title_k is not None:
        fig.suptitle(title_k)
        fig.tight_layout(rect=(0, 0, 1, 0.96))
    else:
        fig.tight_layout()

    # Non bloking plot:
    # When the figure window already exists, plt.show(block=False) alone
    # does not always force a redraw (the GUI event loop may not pump),
    # so explicitly draw and flush events to make the cleared/updated
    # content actually appear on screen.
    fig.canvas.draw_idle()
    plt.show(block=False)
    fig.canvas.flush_events()


def fp_clckcllbck(event, x_v: np.ndarray, y_v: np.ndarray, filename_kc, pltp_s: Dict[str, Any]) -> None:
    """
    fp_clckcllbck(event, x_v, y_v, filename_kc, pltp_s)

    Callback to display the clicked sound, and listen to it...
    """
    # Click position
    if event.inaxes is None or event.xdata is None or event.ydata is None:
        return
    pt = (event.xdata, event.ydata)

    # Closest point...
    d = (x_v - pt[0]) ** 2 + (y_v - pt[1]) ** 2
    idx = int(np.argmin(d))

    # Display
    print(f"Index: {idx}, File: {filename_kc[idx]}")

    # Get the filepath... etc...
    path_s      = squash_ucore.f_getpath()
    file_name_k = filename_kc[idx]
    name_s      = fp_split_names(file_name_k)

    ori_path_pth = path_s.audio_dir_ori_pth / (name_s.snd_name_k + ".wav")
    x_v, sr_hz   = squash_x.f_wavread(ori_path_pth)
    x_v = np.mean(x_v, axis=1)

    y_v = squash_ucore.f_loadgen(file_name_k, sr_hz)

    # Process the gain estimation...
    param_s = {
        "win_opt_k":       pltp_s["meth_k"],
        "tau_ms":          pltp_s["tau_ms"],
        "filt_siz_ms":     pltp_s["tau_ms"],
        "filt_neg_siz_ms": pltp_s["tau_ms"],
    }

    x_v, y_v, _, _ = squash.f_correct(x_v, y_v, sr_hz, None, False)
    xg_v, g_v, _   = squash.f_decomp(x_v, y_v, sr_hz, param_s)
    rig_v = (y_v - xg_v) / g_v

    # Compute the descriptors, and display
    desc_s = squash.f_COMPUTE_ALL_DESC(x_v, y_v, sr_hz)
    _, _, prnt_desc_k = squash_ucore.fp_printdesc(desc_s, list(desc_s.keys()))
    print(prnt_desc_k)

    # Plot: x, y, xg, etc... to figure 2
    ggold_v = float("nan")
    fp_print_sig(x_v, y_v, xg_v, g_v, ggold_v, sr_hz, fignum=2, title_k=Path(file_name_k).name)
    set_data_c({
        "x_v": x_v, "y_v": y_v, "xg_v": xg_v, "g_v": g_v,
        "ggold_v": ggold_v, "sr_hz": sr_hz, "rig_v": rig_v,
    })

    fp_print_play_help()
    print( ' ' )

    # Give the keyboard focus back to figure 1 (the scatter plot), so that
    # key presses (play x/y/g/residual) are received by it rather than by
    # the newly-shown figure 2 (plt.figure(1) alone only changes pyplot's
    # bookkeeping, it doesn't reliably raise/focus the actual GUI window).
    fp_focus_figure(1)



def fp_print_play_help(): 
  print("Play: (x) original, (y) generated, (g) regenerated, (r) residual.")



def fp_keycllbck(event) -> None:
    """
    fp_keycllbck(event)

    Callback to display on a pressed key.
    """
    data_c = get_data_c()
    if data_c is None:
        fp_print_play_help()
        return

    if event.key == "r":
        # data_c = { x_v, y_v, xg_v, g_v, ggold_v, sr_hz }
        squash_x.f_playsound(data_c["y_v"] - data_c["xg_v"], data_c["sr_hz"])

    elif event.key == "x":
        # data_c = { x_v, y_v, xg_v, g_v, ggold_v, sr_hz }
        squash_x.f_playsound(data_c["x_v"], data_c["sr_hz"])

    elif event.key == "y":
        # data_c = { x_v, y_v, xg_v, g_v, ggold_v, sr_hz }
        squash_x.f_playsound(data_c["y_v"], data_c["sr_hz"])

    elif event.key == "g":
        # data_c = { x_v, y_v, xg_v, g_v, ggold_v, sr_hz }
        squash_x.f_playsound(data_c["xg_v"], data_c["sr_hz"])

    else:
        fp_print_play_help()


def fp_plotcmppts(
    ax,
    k: int,
    plt_data_s: PltDataS,
    siz: float,
    light: float,
    pltp_s: Dict[str, Any],
    above_b: bool = False,
):
    """
    h = fp_plotcmppts(ax, k, plt_data_s, siz, light, pltp_s, above_b=False)

    Plot the data for one compressor (a scatter of its descriptor points),
    and bind the click callback to listen to the clicked sound.

    Note: the original Matlab uses ``scatter3`` with a random z
    (``plt_data_s.z_v``) and ``view(2)`` only to randomize the stacking
    order of overlapping points in 2D (display not required to be faithful
    here, see project notes); this Python version uses a plain 2D
    ``scatter`` instead, with the stacking order simply following the
    plotting order of the compressors (``above_b`` still raises a given
    compressor's z-order, matching the "focus" use case).
    """
    idx = np.where(plt_data_s.ic_v == k)[0]

    if plt_data_s.choice_k == "lhs":
        idx = idx[plt_data_s.gen_num[idx] < 64]
    elif plt_data_s.choice_k == "swp":
        idx = idx[plt_data_s.gen_num[idx] > 99]

    col = plt_data_s.cmap_m[k - 1, :] * light
    h = ax.scatter(
        plt_data_s.x_v[idx],
        plt_data_s.y_v[idx],
        s=siz,
        marker=plt_data_s.mark_kc[k - 1],
        facecolor=col,
        edgecolor=col,
        zorder=2 if above_b else 1,
        picker=True,
    )

    # set the callback on click (bound once per axes, since matplotlib
    # dispatches click events at the figure/axes level, unlike Matlab's
    # per-object ButtonDownFcn; the callback itself uses the full data
    # vectors regardless of which point/marker is clicked, same as Matlab)
    if not getattr(ax, "_fp_click_connected", False):
        ax.figure.canvas.mpl_connect(
            "button_press_event",
            lambda event: fp_clckcllbck(
                event, plt_data_s.x_v, plt_data_s.y_v, plt_data_s.Filename, pltp_s
            ),
        )
        ax._fp_click_connected = True

    ax.set_xlim(np.min(plt_data_s.x_v), np.max(plt_data_s.x_v))
    ax.set_ylim(np.min(plt_data_s.y_v), np.max(plt_data_s.y_v))
    ax.grid(True)

    return h


def fp_prepare_fig1(x_desc_name_k: str, y_desc_name_k: str, snd_name_k: str):
    """
    fig, ax = fp_prepare_fig1(x_desc_name_k, y_desc_name_k, snd_name_k)

    Create (clear) figure 1 and its axes for the descriptor scatter plot
    of ``s_explore.py``, with the axis labels and the overview title.
    """
    fig = plt.figure(1)
    fig.clf()
    ax = fig.add_subplot(111)
    ax.set_xlabel(x_desc_name_k)
    ax.set_ylabel(y_desc_name_k)
    ax.set_title(f"{snd_name_k} : Projection of compressed samples to 2D-descriptors plan")
    return fig, ax


def _fp_redraw(fig) -> None:
    """Redraw/show/flush ``fig`` so pending artist changes appear on screen."""
    # Explicitly redraw and flush, since adding/removing the scatter
    # artist alone doesn't trigger a repaint on every backend/event
    # loop - without this, the marker-size change for the focused
    # compressor doesn't become visible on screen.
    fig.canvas.draw_idle()
    plt.show(block=False)
    fig.canvas.flush_events()


def fp_postpare_fig1(fig) -> None:
    """
    fp_postpare_fig1(fig)

    Connect the key-press callback to ``fig`` and draw/show/flush it.
    """
    fig.canvas.mpl_connect("key_press_event", fp_keycllbck)
    _fp_redraw(fig)


def fp_prepare_focus(fig, ax, title_k: str) -> None:
    """
    fp_prepare_focus(fig, ax, title_k)

    Set the axes title and draw/show/flush ``fig``. Used by
    ``s_explore.py``'s per-compressor "focus" loop, right after plotting
    the highlighted scatter with ``fp_plotcmppts(..., above_b=True)`` and
    before the caller itself waits for Space/Enter
    (``fp_wait_advance_key``).
    """
    ax.set_title(title_k)
    _fp_redraw(fig)


def fp_postpare_focus(fig, h) -> None:
    """
    fp_postpare_focus(fig, h)

    Remove the highlighted scatter ``h`` and redraw ``fig``. Used by
    ``s_explore.py``'s per-compressor "focus" loop, after the caller has
    waited for Space/Enter (``fp_wait_advance_key``).
    """
    h.remove()
    fig.canvas.draw_idle()
    fig.canvas.flush_events()


def f_load_quicktest_original(snd_name_k: str) -> Tuple[np.ndarray, float]:
    """
    x_v, sr_hz = f_load_quicktest_original(snd_name_k)

    Load the original sound file (mono) for ``s_quicktest.py``.
    """
    path_s = squash_ucore.f_getpath()
    ori_sound_path_pth = path_s.audio_dir_ori_pth / (snd_name_k + ".wav")
    x_v, sr_hz = squash_x.f_wavread(ori_sound_path_pth)
    x_v = np.mean(x_v, axis=1)
    return x_v, sr_hz


def f_load_quicktest_generated(
    snd_name_k: str, cmp_name_k: str, gen_num: int, sr_hz: float
) -> Tuple[np.ndarray, np.ndarray]:
    """
    y_v, ggold_v = f_load_quicktest_generated(snd_name_k, cmp_name_k, gen_num, sr_hz)

    Load the plugin-generated sound file for ``s_quicktest.py``. The true
    gain is unknown for these, so ``ggold_v`` is all ones.
    """
    gen_num_k = f"{gen_num:02d}"
    gen_sound_path_k = f"./generated-raw/{snd_name_k}/{cmp_name_k}_{gen_num_k}_{snd_name_k}.wav"

    y_v = squash_ucore.f_loadgen(gen_sound_path_k, sr_hz)
    ggold_v = np.ones_like(y_v)  # unknown true gain...
    return y_v, ggold_v


def f_synth_quicktest_mine(
    x_v: np.ndarray, sr_hz: float, noise_lvl_db: float
) -> Tuple[np.ndarray, np.ndarray]:
    """
    y_v, ggold_v = f_synth_quicktest_mine(x_v, sr_hz, noise_lvl_db)

    Synthetically compress ``x_v`` with ``f_compress`` for
    ``s_quicktest.py``'s own test compressor (``cmp_name_k == "mine"``),
    adding noise at ``noise_lvl_db`` dB below the signal RMS.
    """
    compest_param_s = dict(att_time_ms=1, rel_time_ms=10, ratio=2, thre_db=-40)
    y_v, ggold_v = squash.f_compress(x_v, sr_hz, compest_param_s)

    n_y    = y_v.shape[0]
    norm_y = np.sqrt(np.sum(y_v ** 2) / n_y)
    y_v    = y_v + 10 ** (-noise_lvl_db / 20) * norm_y * np.random.randn(*y_v.shape)
    return y_v, ggold_v
