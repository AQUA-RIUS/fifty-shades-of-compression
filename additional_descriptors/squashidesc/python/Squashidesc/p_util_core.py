"""
Core utilities: dataset path resolution, loading of original/generated
sound files, and descriptor-name/csv-line formatting, as used by
``s_preparedesc.py`` to compute and write out the descriptors of the full
dataset.

This Python code is a translation of the original Matlab code.
The translation has been performed by Claude Sonnet 5 (AI assistant),
with the supervision of the initial author.
Matlab sources: ``matlab/f_dspath.m``, ``matlab/lib/f_getpath.m``,
``matlab/lib/f_loadgen.m``, ``matlab/lib/f_getall.m``,
``matlab/lib/f_getorig.m``, ``matlab/lib/f_getdescname.m``,
``matlab/lib/fp_domap.m``, ``matlab/lib/fp_printdesc.m``, and
``matlab/lib/fp_printline.m``.

Matlab author: Rémi Mignot, IRCAM, 2026.
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.

This file is part of Squashidesc module, 
supported by the AQUA-RIUS project (ANR-22-CE23-0022).
"""

import configparser
import math
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, IO, List, Optional, Tuple, Union

import numpy as np
from scipy import signal as scp_sig

import Squashidesc as squash
from . import ext as squash_x


_ENV_VAR = "SQUASHIDESC_DATASET_PATH"
_CONFIG_FILENAME = "squashidesc_config.ini"

_QUOTED_FIELD_RE = re.compile(r'"([^"]*)"')


def _config_file_path() -> Path:
    # python/squashidesc_config.ini, i.e. one level above this package.
    return Path(__file__).resolve().parent.parent / _CONFIG_FILENAME


def get_dataset_path() -> Path:
    """
    Resolve and return the dataset root path.

    Equivalent of matlab/f_dspath.m, but since this Matlab function
    hard-codes an absolute path specific to the original author's disk,
    and this Python code is meant to be redistributed, the dataset path is
    instead resolved from (in this order):

    1. The ``SQUASHIDESC_DATASET_PATH`` environment variable.
    2. A config file ``squashidesc_config.ini`` located next to this
       package (i.e. in the same directory as the top-level ``s_*.py``
       scripts), with the form::

           [dataset]
           path = /path/to/fiftyshadesofcompression

    Download the dataset from: https://zenodo.org/records/21383068
    """
    env_path = os.environ.get(_ENV_VAR)
    if env_path:
        return Path(env_path).expanduser()

    config_path = _config_file_path()
    if config_path.is_file():
        parser = configparser.ConfigParser()
        parser.read(config_path)
        if parser.has_option("dataset", "path"):
            return Path(parser.get("dataset", "path")).expanduser()

    raise RuntimeError(
        "Dataset path not configured. Either set the "
        f"{_ENV_VAR} environment variable, or create a config file at "
        f"{config_path} with the content:\n"
        "[dataset]\n"
        "path = /path/to/fiftyshadesofcompression\n"
    )


def f_dspath() -> Path:
    """
    ds_path = f_dspath()

    Get the path of the dataset.

    Unlike the original Matlab function (which hard-codes an absolute path
    specific to the author's disk), the path is resolved from the
    ``SQUASHIDESC_DATASET_PATH`` environment variable or a config file,
    see ``get_dataset_path`` above.
    """
    return get_dataset_path()


@dataclass
class PathS:
    """Equivalent of the Matlab ``path_s`` structure."""
    audio_dir_pth: Path
    audio_dir_ori_pth: Path
    audio_dir_gen_pth: Path


def f_getpath() -> PathS:
    """
    path_s = f_getpath()

    Get the path of the data (original and generated).

    Note: the original Matlab function uses a ``C_path`` class, specific to
    the author's institute (handling of ``/net/<hostname>/...`` network
    mounts). This is site-specific infrastructure, not reproduced here: a
    plain ``pathlib.Path`` is used instead.
    """
    audio_dir_pth = Path(f_dspath())
    # Pathes:
    return PathS(
        audio_dir_pth=audio_dir_pth,
        audio_dir_ori_pth=audio_dir_pth / "originals",
        audio_dir_gen_pth=audio_dir_pth / "generated-raw",
    )


def f_loadgen(file_k: Union[str, Path], sr_hz: Optional[float] = None) -> np.ndarray:
    """
    y_v = f_loadgen(file_k, sr_hz=None)

    Load the generated file.
    """
    dspath_k = f_dspath()
    gen_sound_path_k = Path(dspath_k) / file_k

    y_v, sry_hz = squash_x.f_wavread(gen_sound_path_k)

    if sr_hz is not None:
        assert sry_hz == sr_hz

    return y_v


@dataclass
class OriginalS:
    """One entry of ``originals_sv``."""
    file_k: str
    name_k: str


@dataclass
class GeneratedS:
    """One entry of ``generated_sv``."""
    file_k: str
    original_k: str
    compressor_k: str


def f_getall() -> Tuple[List[OriginalS], List[GeneratedS]]:
    """
    originals_sv, generated_sv = f_getall()

    Get the list of original sound names, and tested compressors...
    """
    # Read the txt file of the dataset
    path_s     = f_getpath()
    in_csv_pth = path_s.audio_dir_gen_pth / "generated.txt"
    with open(in_csv_pth, "r") as fid:
        lines_c = fid.read().splitlines()

    # Extract the columns
    lines_c = lines_c[1:]
    tok_c = [_QUOTED_FIELD_RE.findall(line) for line in lines_c]

    filespath_c = [tok[0] for tok in tok_c]
    compress_c  = [tok[1] for tok in tok_c]
    original_c  = [tok[2] for tok in tok_c]

    # Build the original list
    originals_sv: List[OriginalS] = []
    generated_sv: List[GeneratedS] = []
    for file_k, compress_k, original_k in zip(filespath_c, compress_c, original_c):
        if compress_k == "original":
            originals_sv.append(OriginalS(file_k=file_k, name_k=original_k))
        else:
            generated_sv.append(
                GeneratedS(file_k=file_k, original_k=original_k, compressor_k=compress_k)
            )

    return originals_sv, generated_sv


def f_getorig(original_s: OriginalS) -> Tuple[np.ndarray, float]:
    """
    x_v, sr_hz = f_getorig(original_s)

    Get the original sound.
    """
    # Full file path
    dspath_k = f_dspath()
    ori_sound_path_k = Path(dspath_k) / original_s.file_k

    # problem with aiff:
    if ori_sound_path_k.suffix == ".aif":
        ori_sound_path_k = ori_sound_path_k.with_suffix(".wav")

    # Extract the sound (mono)
    x_v, sr_hz = squash_x.f_wavread(ori_sound_path_k)
    x_v = np.mean(x_v, axis=1)

    # DC removal
    fc    = 20
    b, a  = scp_sig.butter(2, fc / (sr_hz / 2), btype="high")
    x_v   = scp_sig.lfilter(b, a, x_v)

    return x_v, sr_hz


def f_getdescname() -> Tuple[List[str], str, str]:
    """
    name_kc, csv_k, txt_k = f_getdescname()

    Get the list of descriptor name.
    - name_kc = list of all the descriptor names,
    - csv_k   = string of the csv header,
    - txt_k   = string of the txt header,

    Remark:
    - to get the names, we compute the descriptors for a fake signal...
      In that way, we are sure to get everything...
    """
    sr_hz = 44100
    z_v   = np.random.randn(sr_hz)

    with np.errstate(all="ignore"):
        pseudo_desc_s = squash.f_COMPUTE_ALL_DESC(z_v, z_v, 44100)

    name_kc = list(pseudo_desc_s.keys())

    csv_k = ", ".join(name_kc)
    txt_k = " ".join(f'"{name_k}"' for name_k in name_kc)

    return name_kc, csv_k, txt_k


def fp_domap(key_kc) -> Dict[str, int]:
    """
    mapping = fp_domap(key_kc)

    Do the indice mapping.
    """
    return {key_k: ik for ik, key_k in enumerate(key_kc, start=1)}


def _fmt12(v: float) -> str:
    """
    Format a float like Matlab's ``sprintf('%.12f', v)``: non-finite values
    are printed as ``Inf``/``-Inf``/``NaN`` (Matlab's convention), unlike
    Python's default ``f"{v:.12f}"`` which would print ``inf``/``-inf``/``nan``.
    """
    if math.isnan(v):
        return "NaN"
    if math.isinf(v):
        return "Inf" if v > 0 else "-Inf"
    return f"{v:.12f}"


def fp_printdesc(desc_s: Dict[str, Any], key_kc: List[str]) -> Tuple[str, str, str]:
    """
    csv_desc_k, txt_desc_k, prnt_desc_k = fp_printdesc(desc_s, key_kc)

    Get strings to display descriptors:
    - in the console (with keys),
    - in the csv (without key and with comma),
    """
    assert sorted(key_kc) == sorted(desc_s.keys())

    csv_desc_k  = ", ".join(_fmt12(desc_s[key_k]) for key_k in key_kc)
    txt_desc_k  = " ".join(f'"{_fmt12(desc_s[key_k])}"' for key_k in key_kc)
    prnt_desc_k = ", ".join(f"{key_k} = {desc_s[key_k]:.2f}" for key_k in key_kc)

    return csv_desc_k, txt_desc_k, prnt_desc_k


def fp_printline(
    desc_s: Dict[str, Any],
    icmp: Optional[int],
    file_name_k: str,
    fid_csv: IO[str],
    fid_txt: IO[str],
    name_kc: List[str],
) -> None:
    """
    fp_printline(desc_s, icmp, file_name_k, fid_csv, fid_txt, name_kc)
    """
    print(Path(file_name_k).stem)

    csv_desc_k, txt_desc_k, prnt_desc_k = fp_printdesc(desc_s, name_kc)

    print(prnt_desc_k)
    print()

    # icmp is None for the originals (Matlab passes NaN, printed as "NaN").
    icmp_k = "NaN" if icmp is None else str(icmp)

    fid_csv.write(f'"{file_name_k}", {icmp_k}, {csv_desc_k}\n')
    fid_txt.write(f'"{file_name_k}" {icmp_k} {txt_desc_k}\n')
