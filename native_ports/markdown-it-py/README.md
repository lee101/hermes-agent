# isValidEntityCode

Pure Mojo 1.2 port of `markdown_it/common/utils.py::isValidEntityCode`, based on the supplied Python source and py2mojo draft.

Accepts signed decimal integers representable by Mojo `Int`. Preserves the original control-code, surrogate, noncharacter, upper-bound and negative-input behavior. Excludes arbitrary-precision integers, malformed input, entity decoding and Markdown parsing.

The driver emits one `1` or `0` per argument. Python is used only for differential verification against the installed markdown-it-py function.

```sh
mojo build driver.mojo -o driver
.venv/bin/python -I check.py ./driver
```

Synthetic cases cover range boundaries, permitted controls, negative values and noncharacters across all 17 Unicode planes.
