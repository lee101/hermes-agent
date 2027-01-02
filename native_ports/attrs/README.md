# attrs default init alias

Port of `attr/_make.py::_default_init_alias_for` from the supplied attrs source and py2mojo draft. The Mojo implementation scans past leading ASCII underscores and copies the remaining UTF-8 bytes unchanged. Empty and all-underscore names produce an empty string.

Scope covers valid UTF-8 strings up to 1 MiB. The command-line driver accepts one name per argument and prints one result per line. Argument size limits apply. Embedded NUL and multiline inputs are excluded from the driver protocol. Identifier validation and other attrs behavior are outside scope.

The runtime is pure Mojo 1.2. Build with `mojo build driver.mojo -o driver`. Run `.venv/bin/python -I check.py /path/to/driver` to compare exact output bytes against the installed attrs function on synthetic cases.
