# sniffio

Native Mojo async library detection precedence matching `sniffio.current_async_library`
(sniffio 1.3.1): thread-local override, context variable, then active asyncio loop.

Build `driver.mojo` and run `../../.venv/bin/python check.py /path/to/driver`.
