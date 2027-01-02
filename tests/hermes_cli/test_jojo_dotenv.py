"""Build the optional scanners as described in native_ports/README.md."""

import os
from unittest.mock import patch

import pytest
from dotenv import variables

from hermes_cli import dotenv_parser as parser, jojo_dotenv as native


def test_missing_library(monkeypatch):
    monkeypatch.setattr(native, "_kernel", lambda: None)
    assert parser.resolve_dotenv_assignments([("A", "${B:-default}")], {}) == {"A": "default"}


@pytest.fixture
def scan():
    fn = native._kernel()
    if fn is None:
        pytest.skip("optional Mojo dotenv scanner not installed")
    return fn


def test_backend_selection_and_reads(tmp_path, monkeypatch, scan):
    from hermes_cli import default_plugins, env_loader, managed_scope

    monkeypatch.setattr(managed_scope, "get_managed_dir", lambda: None)
    monkeypatch.setattr(env_loader, "_home_runs_elsewhere", lambda home: False)
    profile = tmp_path / ".env"
    profile.write_text(
        "EMPTY=\nBARE\nMODE=Remote\nHERMES_CONFIG_BACKEND=${MODE:-file}\n"
        "OUT=雪${EMPTY:-bad}|${MISSING:-🥝}|${BARE}\n"
        "NEST=${ABSENT:-${BASE}}\nODD=${X:?${BASE}}\nCOPY=${OUT}\n",
        encoding="utf-8-sig",
    )
    (tmp_path / ".op.env").write_text("MODE=file\nSECOND=${MODE}\n")
    ambient = {"BARE": "ok", "EMPTY": "ambient", "BASE": "x", "MODE": "file"}

    def run():
        with patch.dict(os.environ, ambient, clear=True):
            remote = default_plugins._is_remote_config_backend(tmp_path)
            env = env_loader._bootstrap_env(tmp_path)
            assignments = parser.parse_dotenv_file(profile)
            reads = parser.outside_env_reads(assignments)
            live = {"BARE": "live"}
            resolved = parser.resolve_dotenv_assignments(
                assignments, ambient, live_env=live, live_names=lambda name: name == "OUT",
            )
            assert dict(os.environ) == ambient
            return remote, env, reads, resolved, live

    with monkeypatch.context() as baseline:
        baseline.setattr(native, "_kernel", lambda: None)
        baseline.setattr(native, "_binding_kernel", lambda: None)
        expected = run()
    remote, env, reads, resolved, _ = expected
    assert remote and env["SECOND"] == "Remote"
    assert env["OUT"] == "雪|🥝|ok"
    assert resolved["COPY"] == "雪|🥝|live"
    assert reads["COPY"] == {"MISSING", "BARE"}

    calls = []

    def observed(data, size, rows, capacity):
        count = scan(data, size, rows, capacity)
        calls.append((data, count))
        return count

    monkeypatch.setattr(native, "_kernel", lambda: observed)
    monkeypatch.setattr(variables, "parse_variables", lambda _: pytest.fail("Python fallback"))
    assert run() == expected
    assert (b"${MODE:-file}", 1) in calls
    assert all(count >= 0 for _, count in calls)


def test_byte_ranges_and_limits(scan, monkeypatch):
    reference = variables.parse_variables
    with monkeypatch.context() as strict:
        strict.setattr(variables, "parse_variables", lambda _: pytest.fail("Python fallback"))
        for value in ("", "\0${日:-🥝}\0", "${:-}", "${X:?${Y}}", "é" * 32768, "${}" * 4096):
            assert list(native.parse_variables(value)) == list(reference(value))
    for value in ("\ud800${X}", "é" * 32769, "${}" * 4097):
        assert native._scan(value) is None
        assert list(native.parse_variables(value)) == list(reference(value))


def test_routed_profile_bindings(tmp_path, monkeypatch):
    from dotenv import main, parser as reference
    from hermes_cli.profile_channels import _env_values

    launch = tmp_path / "launch"
    profile = launch / "profiles" / "sat" / ".env"
    profile.parent.mkdir(parents=True)
    monkeypatch.setenv("HERMES_HOME", str(launch))
    monkeypatch.setenv("INSTALL_MODE", "launch-only")
    text = (
        "export 'BASE'=\"snow 雪\\nsecond\" # note\r\n"
        "bad key\r\nCOPY=${BASE}\r\n"
        "MULTI='one\ntwo'\nISOLATED=${INSTALL_MODE:-routed-default}\n"
        "EMPTY= # comment\nHASH=#value\nBARE\n"
    )
    profile.write_bytes(text.encode("utf-16"))
    with monkeypatch.context() as baseline:
        baseline.setattr(native, "_binding_kernel", lambda: None)
        baseline.setattr(native, "_kernel", lambda: None)
        expected = _env_values(profile)
        records = parser.parse_dotenv_bindings_text(text)
    assert expected["COPY"] == "snow 雪\nsecond"
    assert expected["MULTI"] == "one\ntwo"
    assert expected["ISOLATED"] == "routed-default"
    assert expected["HASH"] == "#value"
    assert "EMPTY" not in expected and "BARE" not in expected

    calls = []
    scan = native._binding_kernel()
    if scan is None:
        original = main.DotEnv.parse

        def observed(self):
            calls.append("python")
            return original(self)

        monkeypatch.setattr(main.DotEnv, "parse", observed)
    else:
        def observed(*args):
            result = scan(*args)
            calls.append(result)
            return result

        def forbidden(*args):
            pytest.fail("Python parser fallback")

        monkeypatch.setattr(native, "_binding_kernel", lambda: observed)
        monkeypatch.setattr(main.DotEnv, "parse", forbidden)
        monkeypatch.setattr(main, "parse_stream", forbidden)
        monkeypatch.setattr(reference, "parse_stream", forbidden)
        if native._kernel() is not None:
            monkeypatch.setattr(variables, "parse_variables", forbidden)

    assert _env_values(profile) == expected
    assert (len(records) if scan is not None else "python") in calls
    assert parser.parse_dotenv_bindings_text(text) == records


def test_binding_limits():
    if native._binding_kernel() is None:
        pytest.skip("optional binding scanner not installed")
    for text in ("A=\ud800", "A=" + "x" * 262143, "X\n" * 8193):
        assert native.native_bindings(text) is None
        assert len(parser.parse_dotenv_text(text)) == max(1, text.count("\n"))


def test_startup_and_routed_lookup(tmp_path, monkeypatch):
    from hermes_cli import env_loader, managed_scope

    home = tmp_path / "home"
    routed = home / "profiles" / "sat"
    routed.mkdir(parents=True)
    project = tmp_path / "project.env"
    (home / ".env").write_text(
        "JOJO_BASE=file\nJOJO_BARE\nJOJO_EMPTY=\n"
        "JOJO_FIRST=${JOJO_BASE}|${JOJO_BARE}|${JOJO_EMPTY:-bad}|${JOJO_NONE:-雪}\n"
    )
    project.write_text("JOJO_BASE=project\nJOJO_REF=${JOJO_BASE}\n")
    (routed / ".env").write_text(
        "JOJO_BASE\nJOJO_BASE=${JOJO_BASE:-isolated}/1\nJOJO_BASE\n"
        "JOJO_REMOTE=${JOJO_BASE}\nJOJO_BASE=${JOJO_BASE}/2\n"
    )
    monkeypatch.setattr(managed_scope, "get_managed_dir", lambda: None)
    ambient = {"HOME": str(tmp_path), "HERMES_HOME": str(home), "JOJO_BASE": "shell",
               "JOJO_BARE": "outside", "HERMES_MULTIPLEX_PROFILES": "0"}

    def run():
        with patch.dict(os.environ, ambient, clear=True), patch.object(
            env_loader, "_DOTENV_PUBLISHED", {}
        ), patch.object(env_loader, "_LAUNCH_ENVIRON", None):
            loaded = env_loader.load_hermes_dotenv(
                hermes_home=home, project_env=project, load_external_secrets=False,
            )
            assert loaded == [home / ".env", project]
            remote = env_loader.resolve_home_dotenv(routed, include_managed=False, process_home=False)
            assert "JOJO_REMOTE" not in os.environ
            return os.environ["JOJO_FIRST"], os.environ["JOJO_REF"], remote["JOJO_REMOTE"], remote["JOJO_BASE"]

    with patch.object(native, "_kernel", return_value=None), patch.object(
        native, "_binding_kernel", return_value=None
    ):
        expected = run()
    assert expected == ("file|outside||雪", "file", "isolated/1", "isolated/1/2")
    plan = native._lookup_kernel()
    if plan is None:
        with patch.object(variables.Variable, "resolve", autospec=True,
                          side_effect=variables.Variable.resolve) as fallback:
            assert run() == expected
            assert fallback.called
        return

    def forbidden(*args):
        pytest.fail("Python expansion fallback")

    monkeypatch.setattr(variables, "parse_variables", forbidden)
    monkeypatch.setattr(variables.Variable, "resolve", forbidden)
    monkeypatch.setattr(variables.Literal, "resolve", forbidden)
    monkeypatch.setattr(native, "parse_variables", forbidden)
    if native._order_kernel() is not None:
        monkeypatch.setattr(parser, "_resolve_incrementally", forbidden)
    if native._binding_kernel() is not None:
        from dotenv import main, parser as reference

        monkeypatch.setattr(main.DotEnv, "parse", forbidden)
        monkeypatch.setattr(main, "parse_stream", forbidden)
        monkeypatch.setattr(reference, "parse_stream", forbidden)
    with patch.object(native, "_lookup_kernel") as load:
        load.return_value.side_effect = plan
        assert run() == expected
        assert {call.args[3] for call in load.return_value.call_args_list} == {0, 1}


@pytest.mark.parametrize("override", [True, False])
def test_live_lookup_order_and_predicate(override, monkeypatch):
    assignments = [
        ("BARE", None), ("A", "file"), ("A", None), ("L", "${A}|${BARE}"),
        ("REF", "${L}|${A}|${BARE}"), ("NEXT", "${BARE}"), ("A", "${A}/again"),
    ]

    def run():
        live = {"BARE": "before"}
        calls = []

        def select(key):
            calls.append(key)
            if key == "L":
                live["BARE"] = "after"
            return key in ("L", "NEXT")

        result = parser.resolve_dotenv_assignments(
            assignments, {"A": "outer", "BARE": "frozen"}, override=override,
            live_env=live, live_names=select,
        )
        return result, live, calls

    with patch.object(native, "_kernel", return_value=None):
        expected = run()
    result, live, calls = expected
    assert calls == ["A", "L", "REF", "NEXT", "A"]
    assert result["BARE"] is None and result["NEXT"] == "after"
    assert result["REF"] == "file|before|" + ("file" if override else "outer") + "|frozen"
    assert live["REF"] == "file|before|file|after"
    assert live["A"] == "file/again"
    if native._lookup_kernel() is not None:
        monkeypatch.setattr(native, "parse_variables", lambda _: pytest.fail("Python fallback"))
    assert run() == expected


def test_lookup_matrix():
    from itertools import product

    if native._lookup_kernel() is None:
        pytest.skip("optional Mojo lookup planner not installed")
    layers = [{}, {"X": None}, {"X": ""}, {"X": "外"}, {"X": "\0${Y}"}]
    fragments = ["", "雪", "${X}", "${X:-🥝}", "${X:-}", "${X:?bad}", "${X:-${Y}}", "${Y}"]
    for outer, earlier, override in product(layers, layers, (True, False)):
        merged = outer | earlier if override else earlier | outer
        for a, b in product(fragments, repeat=2):
            expected = "".join(atom.resolve(merged) for atom in variables.parse_variables(a + b))
            assert native.native_expand(a + b, outer, earlier, override) == expected


def test_lookup_fallback_does_not_replay_predicate(monkeypatch):
    # A pre-lookup variables library can still supply tokens.
    monkeypatch.setattr(native, "_lookup_kernel", lambda: None)
    calls = []
    live = {"X": "live"}
    result = parser.resolve_dotenv_assignments(
        [("A", "${X}"), ("B", "${A}")], {"X": "outer"}, live_env=live,
        live_names=lambda key: calls.append(key) or key == "A",
    )
    assert calls == ["A", "B"]
    assert result == {"A": "live", "B": "live"}
    assert live == {"X": "live", **result}


def test_ordered_assignment_matrix(monkeypatch):
    from itertools import product

    if native._order_kernel() is None:
        pytest.skip("optional Mojo assignment planner not installed")
    choices = [("A", None), ("A", ""), ("A", "${A:-a}/雪"), ("A", "${B}"),
               ("B", None), ("B", "${A}|${M:-x}"), ("B", "${B:-b}")]
    lookup = {"A": "outer"}
    for rows in product(choices, repeat=3):
        for override in (True, False):
            with patch.object(native, "_kernel", return_value=None):
                expected = parser.resolve_dotenv_assignments(list(rows), lookup, override=override)
            actual = native.native_ordered(list(rows), lookup, override)
            assert list(actual.items()) == list(expected.items())

    assert native.native_ordered([("A", "")] * 8193, {}, True) is None
    assert native.native_ordered([("A", "${X}" * 4097)], {}, True) is None
    monkeypatch.setattr(native, "_order_kernel", lambda: lambda *args: -1)
    assert parser.resolve_dotenv_assignments([("A", "first"), ("A", "${A}/next")], {}) == {"A": "first/next"}
