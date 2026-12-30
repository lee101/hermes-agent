"""Jojo migration inventory should neither skip unresolved edges nor count dev tooling."""

import json
from importlib import metadata
from types import SimpleNamespace

from scripts import jojo_deps


def test_python_graph_follows_late_extras_and_keeps_unresolved_edges(monkeypatch):
    packages = {
        "base-lib": ["optional; extra == 'speed-up'", "unused; extra == 'docs'"],
        "consumer": ["Base.Lib[speed_up]"],
        "optional": ["consumer", "missing"],
    }

    def lookup(name):
        if name not in packages:
            raise metadata.PackageNotFoundError(name)
        return SimpleNamespace(requires=packages[name], version="1")

    monkeypatch.setattr(metadata, "distribution", lookup)
    graph = jojo_deps.python_graph(["Base_Lib", "consumer", "inactive; python_version < '1'"])
    assert graph["direct"] == ["base-lib", "consumer"]
    assert graph["packages"]["base-lib"]["dependencies"] == ["optional"]
    assert graph["packages"]["optional"]["dependencies"] == ["consumer", "missing"]
    assert graph["missing"] == ["missing"]
    assert graph["packages"]["missing"]["version"] is None


def test_tui_graph_resolves_workspace_alias_and_peer_snapshot():
    lock = {
        "lockfileVersion": "9.0",
        "importers": {
            "ui-tui": {
                "dependencies": {"shared": {"version": "link:../apps/shared"}},
                "devDependencies": {"compiler": {"version": "1"}},
            },
            "apps/shared": {"dependencies": {"alias": {"version": "lib@1(peer@2)"}}},
        },
        "snapshots": {
            "lib@1(peer@2)": {"dependencies": {"peer": "2"}, "optionalDependencies": {"addon": "3"}},
            "peer@2": {},
            "compiler@1": {},
            "lib@1(peer@1)": {},
        },
    }
    graph = jojo_deps.tui_graph(lock)
    assert graph["direct"] == ["apps/shared"]
    assert graph["packages"] == {"lib@1(peer@2)": ["addon@3", "peer@2"], "peer@2": []}
    assert graph["missing"] == ["addon@3"]


def test_locked_graph_includes_nested_extras_and_other_platforms_but_not_dev():
    root = {"name": "app", "version": "1", "source": {"editable": "."},
            "optional-dependencies": {"audio": [{"name": "io", "extra": ["fast"]}]},
            "dev-dependencies": {"test": [{"name": "pytest"}]}}
    io = {"name": "io", "version": "2", "source": {},
          "optional-dependencies": {"fast": [{"name": "lib", "marker": "sys_platform == 'win32'"}]}}
    lib = {"name": "lib", "version": "3", "source": {}, "dependencies": [{"name": "io"}]}
    graph = jojo_deps.locked_python_graph({"package": [root, io, lib]}, {"new": ["other"]})
    assert graph["packages"] == {"io==2": ["lib"], "lib==3": ["io"]}
    assert graph["unlocked_groups"] == ["new"]
    assert not graph["missing"]


def test_zero_package_count_does_not_certify_a_native_runtime(tmp_path, capsys):
    (tmp_path / "uv.lock").write_text(
        '[[package]]\nname = "app"\nversion = "1"\nsource = { editable = "." }\n'
    )
    (tmp_path / "pyproject.toml").write_text(
        '[project]\ndependencies = []\n[project.scripts]\nhermes = "app:main"\n'
    )
    (tmp_path / "pnpm-lock.yaml").write_text(
        "lockfileVersion: '9.0'\nimporters:\n  ui-tui: {}\nsnapshots: {}\n"
    )
    assert jojo_deps.main(tmp_path, ["--json", "--require-complete"]) == 1
    report = json.loads(capsys.readouterr().out)
    assert not report["complete"]
    assert report["python_entry_points"] == {"hermes": "app:main"}
    assert report["tui_lock"]["workspaces"] == ["ui-tui"]
    assert jojo_deps.main(tmp_path, []) == 0
