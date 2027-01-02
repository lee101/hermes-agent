# prompt-toolkit: is_dumb_terminal

Drafted via py2mojo `--function is_dumb_terminal` from prompt-toolkit 3.0.53
`prompt_toolkit/utils.py`. Checks explicit strings only; no TERM lookup,
implicit None argument, terminal I/O or Jojo integration.

Build `mojo build driver.mojo -o /tmp/check-prompt` and run
`../../.venv/bin/python check.py /tmp/check-prompt`. One boolean per argument.
