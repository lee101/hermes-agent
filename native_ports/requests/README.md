# Requests: requote_uri

Drafted with py2mojo `--function requote_uri` from Requests 2.34.2
`requests/utils.py`. Replaced Python quoting helpers with a Mojo UTF-8 byte
scanner, retrying without decoding on invalid ASCII alphanumeric escapes.
Potential percent escapes requiring non-ASCII alphanumeric classification
raise instead of guessing Python Unicode semantics. This helper does not
validate URLs, perform HTTP requests or replace Requests in Jojo.

Build `mojo build driver.mojo -o /tmp/check-requests` and run
`../../.venv/bin/python check.py /tmp/check-requests`. The driver accepts
UTF-8 arguments without embedded NUL and prints one result per line.
