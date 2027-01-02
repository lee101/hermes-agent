"""Inventory, draft or differentially check one dependency slice at a time."""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from importlib.metadata import distribution
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Opt-in contracts for installed sources, not inferred Python types.
SIGNATURES = {
    "python-dateutil": (
        "2.9.0.post0", "dateutil/utils.py", "within_delta",
        "within_delta(dt1: Int128, dt2: Int128, delta: Int128) -> Bool",
    ),
}
TARGETS = {
    "certifi": ("certifi/core.py", "contents"),
    "cryptography": ("cryptography/hazmat/primitives/padding.py", "PKCS7"),
    "defusedxml": ("defusedxml/ElementTree.py", "fromstring"),
    "httptools": ("httptools/parser/__init__.py", "parse_url"),
    "nemo-relay": ("nemo_relay/_tool_result.py", "projected_tool_result"),
    "ptyprocess": ("ptyprocess/util.py", "which"),
    "pyjwt": ("jwt/utils.py", "base64url_encode"),
    "quickjs-ng": ("quickjs/__init__.py", "Context"),
    "resvg-py": ("resvg_py/__init__.py", "svg_to_bytes"),
    "ruamel-yaml-clib": ("_ruamel_yaml.cpython-314-x86_64-linux-gnu.so", "CParser"),
    "truststore": ("truststore/_openssl.py", "_capath_contains_certs"),
    "annotated-doc": ("annotated_doc/main.py", "Doc"),
    "cdp-use": ("cdp_use/client.py", "CDPClient"),
    "jiter": ("jiter/__init__.py", "from_json"),
    "propcache": ("propcache/_helpers_py.py", "under_cached_property"),
    "sniffio": ("sniffio/_impl.py", "current_async_library"),
    "browser-harness": ("browser_harness/video.py", "words"),
    "firecrawl-anydoc": ("anydoc/__init__.py", "_check_parse_mode"),
    "fetch-use": ("fetch_use/client.py", "_validate_method"),
    "pillow-heif": ("pillow_heif/as_plugin.py", "_crop"),
    "frozenlist": ("frozenlist/__init__.py", "FrozenList.insert"),
    "annotated-types": ("annotated_types/__init__.py", "Interval.__iter__"),
    "pydantic-core": ("pydantic_core/core_schema.py", "_dict_not_none"),
    "typing-extensions": ("typing_extensions.py", "_unpack_args"),
    "typing-inspection": ("typing_inspection/introspection.py", "_literal_type_check"),
    "aiosignal": ("aiosignal/__init__.py", "Signal.__repr__"),
    "qrcode": ("qrcode/util.py", "BCH_type_info"),
    "fire": ("fire/parser.py", "SeparateFlagArgs"),
    "aiohappyeyeballs": ("aiohappyeyeballs/utils.py", "pop_addr_infos_interleave"),
    "cffi": ("cffi/cffi_opcode.py", "format_four_bytes"),
    "python-dateutil": ("dateutil/utils.py", "within_delta"),
    "distro": ("distro/distro.py", "LinuxDistribution._parse_lsb_release_content"),
    "croniter": ("croniter/croniter.py", "_is_successor"),
    "pycparser": ("pycparser/c_ast.py", "_repr"),
    "snowballstemmer": ("snowballstemmer/basestemmer.py", "BaseStemmer.in_grouping"),
    "six": ("six.py", "ensure_binary"),
    "wcwidth": ("wcwidth/escape_sequences.py", "strip_sequences"),
    "psutil": ("psutil/_common.py", "usage_percent"),
    "markdown-it-py": ("markdown_it/common/utils.py", "isValidEntityCode"),
    "ruamel-yaml": ("ruamel/yaml/scalarstring.py", "preserve_literal"),
    "watchfiles": ("watchfiles/run.py", "split_cmd"),
    "pillow": ("PIL/Image.py", "getmodebands"),
    "pydantic": ("pydantic/alias_generators.py", "to_snake"),
    "charset-normalizer": ("charset_normalizer/utils.py", "identify_sig_or_bom"),
    "pypng": ("png.py", "check_bitdepth_colortype"),
    "attrs": ("attr/_make.py", "_default_init_alias_for"),
    "httpcore": ("httpcore/_models.py", "enforce_bytes"),
    "h11": ("h11/_headers.py", "get_comma_header"),
    "aiohttp": ("aiohttp/helpers.py", "parse_mimetype"),
    "websockets": ("websockets/headers.py", "build_host"),
    "idna": ("idna/core.py", "check_hyphen_ok"),
    "anyio": ("anyio/_core/_sockets.py", "convert_ipv6_sockaddr"),
    "socksio": ("socksio/utils.py", "split_address_port_from_string"),
    "yarl": ("yarl/_parse.py", "split_netloc"),
    "python-multipart": ("python_multipart/multipart.py", "_parseparam"),
    "multidict": ("multidict/_multidict_py.py", "estimate_log2_keysize"),
    "click": ("click/_compat.py", "strip_ansi"),
    "jinja2": ("jinja2/utils.py", "htmlsafe_json_dumps"),
    "markupsafe": ("markupsafe/_native.py", "_escape_inner"),
    "mdurl": ("mdurl/_encode.py", "encode"),
    "packaging": ("packaging/utils.py", "canonicalize_name"),
    "python-dotenv": ("dotenv/variables.py", "parse_variables"),
    "requests": ("requests/utils.py", "requote_uri"),
    "termcolor": ("termcolor/termcolor.py", "colored"),
    "tomli-w": ("tomli_w/_writer.py", "format_key_part"),
    "urllib3": ("urllib3/util/url.py", "_remove_path_dot_segments"),
    "fastapi": ("fastapi/utils.py", "is_body_allowed_for_status_code"),
    "httpx": ("httpx/_urlparse.py", "normalize_path"),
    "markdown": ("markdown/util.py", "code_escape"),
    "openai": ("openai/_utils/_utils.py", "coerce_boolean"),
    "pathspec": ("pathspec/util.py", "normalize_file"),
    "prompt-toolkit": ("prompt_toolkit/utils.py", "is_dumb_terminal"),
    "pygments": ("pygments/util.py", "html_escape"),
    "rich": ("rich/markup.py", "escape"),
    "starlette": ("starlette/_utils.py", "get_route_path"),
    "tqdm": ("tqdm/utils.py", "_is_ascii"),
    "uvicorn": ("uvicorn/protocols/utils.py", "get_path_with_query_string"),
}


def inventory() -> int:
    """Reconcile local targets with the installed graph, not the cross-platform lock."""
    audit = ROOT.parent / "scripts" / "jojo_deps.py"
    raw = subprocess.check_output([sys.executable, "-I", audit, "--json"], timeout=60)
    core = json.loads(raw)["python_core"]
    packages = set(core["packages"])
    registered = packages.intersection(TARGETS)
    print(f"{len(registered)}/{len(packages)} reachable packages have a registered slice "
          "(not a test result or replacement)")
    remaining = packages - registered
    direct = set(core["direct"])
    for group, names in (("Direct", remaining & direct), ("Transitive", remaining - direct)):
        print(f"{group} without a slice ({len(names)}): {', '.join(sorted(names))}")
    stale = set(TARGETS) - packages
    if stale:
        print("Outside installed core:", ", ".join(sorted(stale)))
    if core["missing"]:
        print("Missing:", ", ".join(core["missing"]))
    return int(bool(stale or core["missing"]))


def check(folder: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        driver = Path(tmp) / "driver"
        subprocess.run(["mojo", "build", "driver.mojo", "-o", driver],
                       cwd=folder, check=True, timeout=90)
        subprocess.run([sys.executable, "-I", "check.py", driver],
                       cwd=folder, check=True, timeout=60)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--inventory", action="store_true", help="compare targets with the installed core graph")
    mode.add_argument("--draft", type=Path, help="new scratch directory; requires py2mojo on PATH")
    parser.add_argument("--specialize", action="store_true",
                        help="apply reviewed, version-matched signatures to --draft; other drafts stay raw")
    parser.add_argument("projects", nargs="*")
    args = parser.parse_args()
    if args.specialize and not args.draft:
        parser.error("--specialize requires --draft")
    if args.inventory:
        if args.projects:
            parser.error("--inventory covers the entire graph; omit project names")
        return inventory()
    names = args.projects or list(TARGETS)
    for name in names:
        if name not in TARGETS:
            parser.error(f"unknown project: {name}")
    if args.draft:
        args.draft.mkdir()
    failed = []
    for name in names:
        folder = ROOT / name
        module, function = TARGETS[name]
        try:
            dist = distribution(name)
            files = ("port.mojo", "driver.mojo", "check.py", "README.md")
            ready = all((folder / file).is_file() for file in files)
            state = "candidate (not checked)" if ready else "incomplete"
            print(f"{name} {dist.version} {function}: {state}", flush=True)
            if args.draft:
                target = args.draft / f"{name}.py"
                shutil.copyfile(dist.locate_file(module), target)
                flags = ["--omit-lru-cache"] if name in {"aiohttp", "yarl"} else []
                if name == "distro":
                    flags = ["--omit-staticmethod"]
                if args.specialize and name in SIGNATURES:
                    version, reviewed_module, reviewed_function, signature = SIGNATURES[name]
                    if (dist.version, module, function) != (version, reviewed_module, reviewed_function):
                        raise ValueError("signature needs review for this distribution version or target")
                    print(f"  specialized: {signature}", flush=True)
                    flags.extend(["--signature", signature])
                subprocess.run(["py2mojo", "--function", function, *flags, target], check=True, timeout=30)
            elif args.check:
                if not ready:
                    raise FileNotFoundError(f"incomplete candidate: {folder}")
                check(folder)
        except (ImportError, OSError, ValueError, subprocess.SubprocessError) as error:
            print(f"{name}: {error}", file=sys.stderr)
            failed.append(name)
    if failed:
        print("Failed:", ", ".join(failed), file=sys.stderr)
    elif args.check:
        print(f"{len(names)} slice checks passed; no package replacement implied")
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
