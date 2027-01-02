# defusedxml

Native Mojo XML DTD, entity expansion, and external reference guard matching
`defusedxml.ElementTree.fromstring` (defusedxml 0.7.1) policy checks.
Skips XML comments and CDATA sections when detecting `<!DOCTYPE`, `<!ENTITY`,
and external `SYSTEM`/`PUBLIC` references.

Build `driver.mojo` and run `../../.venv/bin/python check.py /path/to/driver`.
