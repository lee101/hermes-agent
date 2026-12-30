"""Hermes execution environment backends: one BaseEnvironment ABC for running shell commands
in a specific context (local, Docker, SSH, Modal direct/Nous-managed, Daytona, Vercel Sandbox;
plugin backends register through ``agent.terminal_env_registry``). ``terminal_tool._create_environment``
selects the backend from TERMINAL_ENV."""

from typing import TYPE_CHECKING

from hermes_agent.compat.loaded_modules import rebind_loaded_modules

if TYPE_CHECKING:
    from terminal_backends.environment import BaseEnvironment

rebind_loaded_modules(__name__)

__all__ = ["BaseEnvironment"]


def __getattr__(name: str):
    # CLI parser construction needs remote quoting helpers, not the executor
    # and its model metadata / plugin SDK dependency tree.
    if name == "BaseEnvironment":
        from terminal_backends.environment import BaseEnvironment

        globals()[name] = BaseEnvironment
        return BaseEnvironment
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
