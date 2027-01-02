"""Native Mojo async runtime detector matching sniffio.current_async_library."""


def current_async_library(thread_local_name: String, cvar_name: String, asyncio_running: Bool) raises -> String:
    """Resolve active async library precedence matching sniffio._impl.current_async_library."""
    if thread_local_name.byte_length() > 0:
        return thread_local_name
    if cvar_name.byte_length() > 0:
        return cvar_name
    if asyncio_running:
        return "asyncio"
    raise Error("unknown async library, or not in async context")
