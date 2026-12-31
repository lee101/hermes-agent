"""Opt-in native execution inside the existing supervised local Bash wrapper."""

import os
import re
import shlex
import sys


def local_binary(env) -> str:
    from terminal_backends.hosted_scope import hosted_scope
    from terminal_backends.local import LocalEnvironment

    # No sandbox subclasses, plugins, remote/hosted work or PATH lookup.
    if sys.platform != "linux" or type(env) is not LocalEnvironment or hosted_scope() is not None:
        return ""
    path = os.environ.get("JOJO_MASH", "")
    if not os.path.isabs(path) or not os.path.isfile(path) or not os.access(path, os.X_OK):
        return ""
    return path


_COMMANDS = frozenset("ls pwd cat echo true false grep rg sed head tail uniq tr cut wc".split())


def fast_branch(path: str, command: str, marker: str, cwd_report: str, close_fds: str) -> str:
    """Try one read-only plan. Only a pre-execution miss (125) may reach eval."""
    if (len(command) > 4096 or re.search(r"[\n\r$\\`<>();]|(?<!&)&(?!&)", command)
            or "__HERMES_" in command):
        return ""
    # A cheap admission filter, not a second shell parser. Mash validates the
    # complete AST. Limit the optimization to calls that could save a process.
    names = set()
    for part in re.split(r"\|\|?|&&", command):
        match = re.match(r"\s*([a-z]+)(?:\s|$)", part)
        if not match or match[1] not in _COMMANDS:
            return ""
        names.add(match[1])
    if not names.difference({"echo", "true", "false", "pwd"}):
        return ""
    guards = " && ".join(
        f"! builtin declare -F {name} >/dev/null && ! builtin alias {name} >/dev/null 2>&1"
        for name in sorted(names)
    )
    # Like the ordinary wrapper, keep the source off argv, split the control
    # marker in the script and close all inherited snapshot/secret descriptors.
    token = shlex.quote(marker[:8]) + "''" + shlex.quote(marker[8:])
    return (
        'if [[ ! -o pipefail && ! -o posix && ! -v MASH_EXPRESSION && ! -v MASH_PIPE_MARKER ]]'
        f' && {guards}; then\n'
        f'  if MASH_EXPRESSION={shlex.quote(command)} MASH_PIPE_MARKER={token} '
        f'{shlex.quote(path)} --session-v1{close_fds}; then __hermes_mash_rc=0; '
        'else __hermes_mash_rc=$?; fi\n'
        '  if [[ $__hermes_mash_rc != 125 ]]; then\n'
        # A native plan cannot change shell state. Keep the exact previous
        # snapshot generation instead of exporting and atomically replacing it.
        f'    {cwd_report}\n'
        '    exit "$__hermes_mash_rc"\n'
        '  fi\n'
        '  builtin unset __hermes_mash_rc\n'
        'fi'
    )
