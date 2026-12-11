"""
Compute and prepare the descriptor of the full dataset: for every
original sound and every plugin-generated (compressed) sound, compute
the descriptors and write them to ``./data/desc.csv`` (comma-separated)
and ``./data/desc.txt`` (quoted, space-separated, for CataRT).

Run this script from the ``python/`` directory (or with it on
``sys.path``), so that the ``Squashidesc`` package can be imported.

This Python code is a translation of the original Matlab code.
The translation has been performed by Claude Sonnet 5 (AI assistant),
with the supervision of the initial author.
Original matlab source: ``matlab/s_preparedesc.m``.

Matlab author: Rémi Mignot, IRCAM, 2026.
Translation to Python: Claude Sonnet 5,
    with the supervision of Rémi Mignot, IRCAM, 2026.

This file is part of Squashidesc module, 
supported by the AQUA-RIUS project (ANR-22-CE23-0022).
"""

import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import Squashidesc as squash
import Squashidesc.p_util_core as squash_ucore

# ------------------------------------------------------------------------------
# Prepare descriptors...

# Get the descriptor names
desc_name_kc, csv_header_k, txt_header_k = squash_ucore.f_getdescname()

# Create output files (csv and formatted txt for catart)
# Note: opened with buffering=1 (line-buffered) so that each line is
# flushed to disk as soon as it is written, instead of staying in an
# internal buffer until it fills up or the file is closed - this run
# can take a long time (thousands of files), so this lets the output
# files be tailed/inspected live while it's still running.
out_dir_pth = Path("./data")
out_dir_pth.mkdir(parents=True, exist_ok=True)
with open(out_dir_pth / "desc.csv", "w", buffering=1) as fid_csv, \
        open(out_dir_pth / "desc.txt", "w", buffering=1) as fid_txt:

    # Do the header.
    fid_csv.write(f"Filename, plugnum, {csv_header_k}\n")
    fid_txt.write(f'"Filename" "plugnum" {txt_header_k}\n')

    # Get the list of original and generated files...
    origin_list_sv, gener_list_sv = squash_ucore.f_getall()

    # Compressor number mapping
    comp_kc = sorted(set(gener_s.compressor_k for gener_s in gener_list_sv))
    comp_d  = squash_ucore.fp_domap(comp_kc)

    # ----------------------------------------------------------------------
    # Loop over the originals
    orig_signals_d = {}
    for orig_s in origin_list_sv:

        # Extract the signal
        x_v, sr_hz = squash_ucore.f_getorig(orig_s)

        # Descriptors... (for compression that's fake: comparison between x and x !)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            # Note: in the original Matlab, this line calls `f_cmpt_desc`,
            # a function that does not exist anywhere in the codebase
            # (matlab/ or matlab/lib/): this is a bug in s_preparedesc.m.
            # Given the identical (x_v, y_v, sr_hz) signature used
            # everywhere else, it is ported here as the evidently
            # intended `f_COMPUTE_ALL_DESC`.
            desc_s = squash.f_COMPUTE_ALL_DESC(x_v, x_v, sr_hz)

        # Display the line, and print it to the output files
        squash_ucore.fp_printline(desc_s, None, orig_s.file_k, fid_csv, fid_txt, desc_name_kc)

        # Store the signal for later...
        #   -> dictionary with key = original sound name
        orig_signals_d[orig_s.name_k] = (x_v, sr_hz)

    # ----------------------------------------------------------------------
    # Loop over the generated...
    for gener_s in gener_list_sv:

        # get back the corresponding original sound... and sr_hz
        x_v, sr_hz = orig_signals_d[gener_s.original_k]

        # Load the generated sound file
        y_v = squash_ucore.f_loadgen(gener_s.file_k, sr_hz)

        # Compute the descriptors:
        desc_s = squash.f_COMPUTE_ALL_DESC(x_v, y_v, sr_hz)

        # Print the line of descriptors.
        icmp = comp_d[gener_s.compressor_k]
        squash_ucore.fp_printline(desc_s, icmp, gener_s.file_k, fid_csv, fid_txt, desc_name_kc)
