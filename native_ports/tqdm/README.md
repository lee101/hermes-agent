# tqdm: _is_ascii

Drafted from tqdm 4.70.1 `tqdm/utils.py` using py2mojo `--function _is_ascii`.
The native UTF-8 scan checks the actual Latin-1 threshold, not strict ASCII.
Only the string branch is ported, not stream detection or Jojo integration.

Build `mojo build driver.mojo -o /tmp/check-tqdm` and run
`../../.venv/bin/python check.py /tmp/check-tqdm`. One boolean per argument.
