# Squashidesc (Python)

Python version of the Squashidesc project.
This sub-module computes the *squashiness* descriptor (and others) of [1](#reference).

## Requirements

See [requirements.txt](requirements.txt).

```bash
pip install -r requirements.txt
```

## Dataset and configuration

The dataset must be downloaded from Zenodo: [dataset link](https://doi.org/10.5281/zenodo.24024795).

Its path is defined in [squashidesc_config.ini](squashidesc_config.ini):
```ini
[dataset]
path = /path/to/your/dataset
```

## Run

Run the scripts from the `python/` directory.

- Prepare descriptors (generates `data/desc.csv` and `data/desc.txt`):

```bash
python s_preparedesc.py
```

- Quick test:

```bash
python s_quicktest.py
```

- Interactive descriptor exploration (needs `data/desc.csv`):

```bash
python s_explore.py
```

## Origin and Credits

- Matlab project origin: this repository includes a Python translation of the original Matlab workflow.
- Matlab author: Remi Mignot, IRCAM, 2026.
- AI conversion assistant: GitHub Copilot, Claude Sonnet 5.
- Supervision of the Python translation: Remi Mignot, IRCAM, 2026.
- Project name: Squashidesc.

## Acknowledgment

This work is funded by the AQUA-RIUS project (ANR-22-CE23-0022).

## Reference

[1] D. Schwarz, R. Mignot, C. Peladeau, H. Sun, E. Demoulin, G. Peeters, H. Maaref and D. Fourer,
"Fifty Shades of Compression: Interactive Navigation in Dynamic Range Compression Plugins,"
in Proceedings of the Sound and Music Computing Conference (SMC), Zagreb, Croatia, 2026.

```bibtex
@inproceedings{schwarz2026fifty,
	author    = {Schwarz, Diemo and Mignot, R{\'e}mi and
                 Peladeau, C{\^o}me and Sun, Haoran and
                 Demoulin, {\'E}tienne and Peeters, Geoffroy and 
                 Maaref, Hichem and Fourer, Dominique},
	title     = {Fifty Shades of Compression: 
                 Interactive Navigation in Dynamic 
                 Range Compression Plugins},
	booktitle = {Proceedings of the 
                 Sound and Music Computing Conference (SMC)},
	year      = {2026},
	address   = {Zagreb, Croatia}
}
```
