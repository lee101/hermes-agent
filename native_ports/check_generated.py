"""Build unedited drafts from installed dependencies; run only on trusted sources."""
import shutil
import subprocess
import sys
import tempfile
from importlib.metadata import distribution
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def verify(name: str, module: str, function: str) -> None:
    dist = distribution(name)
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        source = tmp / "port.py"
        shutil.copyfile(dist.locate_file(module), source)
        subprocess.run(["py2mojo", "--function", function, source], check=True, timeout=30)
        snapshot = ROOT / name / "port.mojo"
        if name != "markdown-it-py" and snapshot.read_bytes() != source.with_suffix(".mojo").read_bytes():
            raise SystemExit(f"{name} {dist.version}: generated source differs from reviewed snapshot")
        driver = tmp / "driver.mojo"
        argument = "Int(args[i])" if function == "isLetter" else "args[i]"
        driver.write_text(
            f"from port import {function}\nfrom std.sys import argv\n\n"
            "def main() raises:\n    var args = argv()\n    for i in range(1, len(args)):\n"
            f"        print({function}({argument}))\n"
        )
        binary = tmp / "driver"
        subprocess.run(["mojo", "build", driver, "-o", binary], cwd=tmp, check=True, timeout=90)
        if function == "isLetter":
            from markdown_it.rules_inline.html_inline import isLetter

            cases = [*range(256), -1, 0x3BB, 0x1F680, 0x10FFFF]
            result = subprocess.check_output([binary, *map(str, cases)], text=True, timeout=10)
            if result.splitlines() != [str(isLetter(ch)) for ch in cases]:
                raise SystemExit("isLetter output mismatch")
            print(f"isLetter: {len(cases)} matched")
            return
        checker = ROOT / ("openai" if name == "openai" else "markdown") / "check.py"
        flags = ["--markdown-it"] if name == "markdown-it-py" else []
        subprocess.run([sys.executable, "-I", checker, binary, *flags], check=True, timeout=30)


def verify_dateutil() -> None:
    """Build the actual wave output, never the handwritten port."""
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        drafts = tmp / "drafts"
        subprocess.run([sys.executable, "-I", ROOT / "wave.py", "--draft", drafts,
                        "--specialize", "python-dateutil"], check=True, timeout=45)
        (drafts / "python-dateutil.mojo").rename(tmp / "port.mojo")
        driver = tmp / "driver.mojo"
        driver.write_text(
            "from port import within_delta\nfrom std.sys import argv\n\n"
            "def main() raises:\n    var args = argv()\n"
            "    print(Int(within_delta(Int128(Int(args[1])), Int128(Int(args[2])), Int128(Int(args[3])))))\n"
        )
        binary = tmp / "driver"
        subprocess.run(["mojo", "build", driver, "-o", binary], cwd=tmp, check=True, timeout=90)
        subprocess.run([sys.executable, "-I", ROOT / "python-dateutil" / "check.py", binary],
                       cwd=tmp, check=True, timeout=60)


if __name__ == "__main__":
    verify("markdown", "markdown/util.py", "code_escape")
    verify("markdown-it-py", "markdown_it/common/utils.py", "escapeHtml")
    verify("markdown-it-py", "markdown_it/rules_inline/html_inline.py", "isLetter")
    verify("openai", "openai/_utils/_utils.py", "coerce_boolean")
    verify_dateutil()
