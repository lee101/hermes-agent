# termcolor: forced foreground colors

Drafted via py2mojo `--function colored` from termcolor 3.4.0
`termcolor/termcolor.py`. The Mojo implementation uses a compile-time palette
for all 17 foreground names including the grey alias, with `force_color=True`
and string text only. Unknown names raise an error. No environment detection,
backgrounds, attributes, RGB, arbitrary objects or Jojo integration.

Build `mojo build driver.mojo -o /tmp/check-termcolor` and run
`../../.venv/bin/python check.py /tmp/check-termcolor`. The driver takes
UTF-8 COLOR TEXT argument pairs and prints each result with a trailing newline.
