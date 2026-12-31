"""Exercise Jojo's optional JIT through the real local execute_code boundary."""
import json
import os
from pathlib import Path
import sys

import pytest

from tools.code_execution_tool import build_execute_code_schema, execute_code
from tools.code_kernel import shutdown_all_kernels


pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="Linux Mojo toolchain")


@pytest.fixture(autouse=True)
def local_project(monkeypatch):
    shutdown_all_kernels()
    monkeypatch.setenv("TERMINAL_ENV", "local")
    monkeypatch.delenv("JOJO_MOJO", raising=False)
    monkeypatch.setattr("tools.code_execution_tool._load_config",
                        lambda: {"mode": "project", "timeout": 90})
    yield
    shutdown_all_kernels()


def cell(code, owner="jojo-jit"):
    result = json.loads(execute_code(code, task_id=owner))
    assert result["status"] == "success", result
    return result["output"].strip()


SQUARES = """from mojosub import jit
@jit
def squares(n: int) -> int:
    total = 0
    for i in range(n):
        total += i * i
    return total
print(squares(10), squares(11))
"""


def test_schema_is_local_project_only(monkeypatch):
    default = build_execute_code_schema(mode="project")
    assert "mojosub" not in default["description"]
    monkeypatch.setenv("JOJO_MOJO", "mojo")
    assert build_execute_code_schema(mode="project") == default
    monkeypatch.setenv("JOJO_MOJO", "/opt/mojo/bin/mojo")
    assert "mojosub" in build_execute_code_schema(mode="project")["description"]
    assert "mojosub" not in build_execute_code_schema(mode="strict")["description"]
    monkeypatch.setattr("tools.terminal_tool._get_env_config", lambda: {"env_type": "docker"})
    assert build_execute_code_schema(mode="project") == default


def test_failed_build_keeps_python_and_isolates_compiler(tmp_path, monkeypatch):
    compiler = tmp_path / "compiler with spaces"
    compiler.write_text("""#!/bin/sh
if [ "$1" = --version ]; then echo test; exit 0; fi
[ -z "$HERMES_RPC_TOKEN$HERMES_RPC_SOCKET$HERMES_KERNEL_SENTINEL" ] || exit 42
[ "$HOME" = "$PWD" ] && [ "$HOME" = "$TMPDIR" ] || exit 43
echo isolated-failure
exit 1
""")
    compiler.chmod(0o700)
    monkeypatch.setenv("JOJO_MOJO", str(compiler))
    assert cell(SQUARES) == "285 385"
    assert cell("print(squares.wait(10), squares(12), squares.stats.mojo_calls)") == "True 506 0"
    assert "isolated-failure" in cell("print(squares.stats.last_error)")
    where = "import mojosub; print(mojosub.__file__)"
    package = Path(cell(where))
    assert package.is_file()
    assert package != Path(cell(where, owner="other-owner"))
    monkeypatch.delenv("JOJO_MOJO")
    assert cell("print('squares' in globals())") == "False"
    shutdown_all_kernels()
    assert not package.exists()


def test_unsupported_python_never_needs_compiler(monkeypatch):
    monkeypatch.setenv("JOJO_MOJO", "/no/such/mojo")
    assert cell("""from mojosub import jit
@jit
def reverse(text):
    return text[::-1]
print(reverse('abcd'), reverse('hello'), reverse.stats.mojo_calls)
""") == "dcba olleh 0"


def test_real_mojo_across_cells(monkeypatch):
    compiler = os.environ.get("JOJO_TEST_MOJO")
    if not compiler:
        pytest.skip("set JOJO_TEST_MOJO to an absolute Mojo compiler path")
    monkeypatch.setenv("JOJO_MOJO", compiler)
    assert cell(SQUARES) == "285 385"
    assert cell("print(squares.wait(75), squares.stats.last_error)") == "True None"
    assert cell("""for n in range(100000, 100008):
    assert squares(n) == squares.fn(n)
print(squares.stats.compiles, squares.stats.mojo_calls > 0, squares.stats.verify_failures)
""") == "1 True 0"
