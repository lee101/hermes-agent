# ptyprocess

Native Mojo POSIX executable path resolution matching `ptyprocess.util.which`
(ptyprocess 0.7.0) using `access(path, X_OK)` and regular-file checks.

Build `driver.mojo` and run `../../.venv/bin/python check.py /path/to/driver`.
