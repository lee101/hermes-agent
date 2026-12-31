"""Opt-in native execution inside the existing supervised local Bash wrapper."""

import os
import re
import shlex
import sys


def configured_binary() -> str:
    """Check launch configuration without executing or searching for a binary."""
    path = os.environ.get("JOJO_MASH", "")
    if sys.platform != "linux" or not os.path.isabs(path):
        return ""
    return path if os.path.isfile(path) and os.access(path, os.X_OK) else ""


def local_binary(env) -> str:
    from terminal_backends.hosted_scope import hosted_scope
    from terminal_backends.local import LocalEnvironment

    # No sandbox subclasses, plugins, remote/hosted work or PATH lookup.
    if type(env) is not LocalEnvironment or hosted_scope() is not None:
        return ""
    return configured_binary()


_BUILTINS = frozenset("pwd echo printf true false test [ :".split())
_COMMANDS = _BUILTINS | frozenset(
    "ls cat grep rg sed head tail uniq tr cut wc sort seq awk basename dirname".split()
)
_QUOTED = re.compile(r"""(?:'[^']*'|"(?:[^"$`\\]|\\.)*")""")
_DYNAMIC = re.compile(r"""['"$\\`>()*?{}~#]|<<|(?<!&)&(?!&)""")


def _candidates(command: str) -> set[str]:
    # Mask complete literal words for routing only. Never reconstruct the
    # expression: Mash plans the original text, as does Bash on a miss.
    if len(command) > 4096 or "\n" in command or "\r" in command or "__HERMES_" in command:
        return set()
    masked = _QUOTED.sub("@", command)
    if _DYNAMIC.search(masked):
        return set()
    names = set()
    for part in re.split(r"\|\|?|&&|;", masked):
        match = re.match(r"[ \t]*(?:![ \t]+)*([a-z]+|\[|:)(?=[ \t<]|$)", part)
        if not match or match[1] not in _COMMANDS or "[" in part[match.end():]:
            return set()
        names.add(match[1])
    return names if names - _BUILTINS else set()


def fast_branch(path: str, command: str, marker: str, cwd_report: str, close_fds: str) -> str:
    """Try one read-only plan. Only a pre-execution miss (125) may reach eval."""
    names = _candidates(command)
    if not names:
        return ""
    guards = " && ".join(
        f"! builtin declare -F {name} >/dev/null && ! builtin alias {name} >/dev/null 2>&1"
        for name in map(shlex.quote, sorted(names))
    )
    executable = shlex.quote(path)
    # Like the ordinary wrapper, keep the source off argv, split the control
    # marker in the script and close all inherited snapshot/secret descriptors.
    token = shlex.quote(marker[:8]) + "''" + shlex.quote(marker[8:])
    return (
        'if [[ ! -o pipefail && ! -o posix && ! -o errexit && ! -v __hermes_mash_rc'
        ' && ! -v MASH_EXPRESSION && ! -v MASH_PIPE_MARKER'
        f' && -f {executable} && -x {executable} ]]'
        f' && {guards}; then\n'
        f'  if MASH_EXPRESSION={shlex.quote(command)} MASH_PIPE_MARKER={token} '
        f'{executable} --session-v1{close_fds}; then __hermes_mash_rc=0; '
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
