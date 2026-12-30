"""Offline migration audit, not a test of the optional native accelerators.

Follow installed Python metadata for this interpreter and the locked TUI graph
(including optional packages, not dev dependencies). Also walk uv.lock across
all platforms with every locked project extra enabled. No packages are imported
to walk their metadata. Neither graph establishes execution or feature parity.
"""
from __future__ import annotations

import argparse
import json
import posixpath
import tomllib
from collections import defaultdict, deque
from importlib import metadata
from pathlib import Path

from packaging.markers import default_environment
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name
from ruamel.yaml import YAML


def python_graph(requirements: list[str]) -> dict:
    environment = default_environment()
    pending = deque()
    edges = defaultdict(set)
    installed = {}
    expanded = set()

    def enqueue(parent: str, declarations: list[str], extra: str = "") -> None:
        for line in declarations:
            dep = Requirement(line)
            if dep.marker and not dep.marker.evaluate({**environment, "extra": extra}):
                continue
            name = canonicalize_name(dep.name)
            edges[parent].add(name)
            pending.append((name, ""))
            pending.extend((name, canonicalize_name(e)) for e in dep.extras)

    enqueue(".", requirements)
    while pending:
        name, extra = pending.popleft()
        # A later parent can activate a new extra on an already visited package.
        if (name, extra) in expanded:
            continue
        expanded.add((name, extra))
        if name not in installed:
            try:
                installed[name] = metadata.distribution(name)
            except metadata.PackageNotFoundError:
                installed[name] = None
        dist = installed[name]
        if dist is not None:
            enqueue(name, dist.requires or [], extra)
    return {
        "python": environment["python_full_version"],
        "platform": environment["sys_platform"],
        "direct": sorted(edges["."]),
        "packages": {
            name: {"version": dist.version if dist is not None else None,
                   "dependencies": sorted(edges[name])}
            for name, dist in installed.items()
        },
        "missing": sorted(name for name, dist in installed.items() if dist is None),
    }


def locked_python_graph(lock: dict, declared: dict) -> dict:
    """Union of locked runtime branches, not a simultaneously installable set."""
    packages = defaultdict(list)
    for package in lock["package"]:
        packages[package["name"]].append(package)
    root = next(pkg for pkg in lock["package"] if pkg["source"].get("editable") == ".")
    groups = root.get("optional-dependencies", {})
    pending = deque([(root["name"], root["version"], "")])
    pending.extend((root["name"], root["version"], extra) for extra in groups)
    seen, missing = set(), set()
    edges = defaultdict(set)
    while pending:
        name, version, extra = pending.popleft()
        matches = [p for p in packages[name] if not version or p["version"] == version]
        if not matches:
            missing.add(name)
        for pkg in matches:
            key = name + "==" + pkg["version"]
            if (key, extra) in seen:
                continue
            seen.add((key, extra))
            deps = (pkg.get("optional-dependencies", {}).get(extra, []) if extra
                    else pkg.get("dependencies", []))
            edges[key].update(dep["name"] for dep in deps)
            for dep in deps:
                for feature in ("", *dep.get("extra", [])):
                    pending.append((dep["name"], dep.get("version"), feature))
    edges.pop(root["name"] + "==" + root["version"])
    return {
        "groups": sorted(groups),
        "unlocked_groups": sorted(canonicalize_name(k) for k, v in declared.items()
                                  if v and canonicalize_name(k) not in groups),
        "packages": {k: sorted(v) for k, v in edges.items()},
        "missing": sorted(missing),
    }


def tui_graph(lock: dict) -> dict:
    if str(lock["lockfileVersion"]) != "9.0":
        raise ValueError("Expected pnpm lockfile v9")
    importers, snapshots = lock["importers"], lock["snapshots"]
    root = "ui-tui"
    pending = deque([root])
    edges = {}
    missing = set()
    while pending:
        key = pending.popleft()
        if key in edges or key in missing:
            continue
        node = importers.get(key, snapshots.get(key))
        if node is None:
            missing.add(key)
            continue
        children = set()
        for group in ("dependencies", "optionalDependencies"):
            for name, value in node.get(group, {}).items():
                version = value["version"] if isinstance(value, dict) else value
                if version.startswith("link:"):
                    child = posixpath.normpath(posixpath.join(key, version[5:]))
                else:
                    # Aliases already include the package name. Retain the peer
                    # context in the key: it can change the transitive closure.
                    child = version if version in snapshots else f"{name}@{version}"
                children.add(child)
                pending.append(child)
        edges[key] = sorted(children)
    return {
        "workspaces": sorted(edges.keys() & importers.keys()),
        "direct": edges.get(root, []),
        "packages": {k: v for k, v in edges.items() if k in snapshots},
        "workspace_dependencies": {k: v for k, v in edges.items() if k in importers},
        "missing": sorted(missing),
    }


def audit(root: Path) -> dict:
    with (root / "pyproject.toml").open("rb") as source:
        project = tomllib.load(source)["project"]
    with (root / "pnpm-lock.yaml").open("rb") as source:
        tui = tui_graph(YAML(typ="safe").load(source))
    core = python_graph(project["dependencies"])
    optional = project.get("optional-dependencies", {})
    with (root / "uv.lock").open("rb") as source:
        locked = locked_python_graph(tomllib.load(source), optional)
    # A zero-dependency console script or TUI workspace still needs a host.
    blockers = []
    if project.get("scripts"):
        blockers.append("CPython entry points")
    if tui["workspaces"]:
        blockers.append("Node/Ink TUI workspace")
    if core["packages"]:
        blockers.append("Python core dependencies")
    if any(optional.values()):
        blockers.append("optional Python dependencies")
    if tui["packages"]:
        blockers.append("TUI runtime dependencies")
    if locked["packages"]:
        blockers.append("locked Python runtime dependencies")
    if core["missing"] or tui["missing"] or locked["missing"] or locked["unlocked_groups"]:
        blockers.append("unresolved dependencies")
    return {
        "complete": not blockers,
        "blockers": blockers,
        "python_entry_points": project.get("scripts", {}),
        "python_core": core,
        "python_lock": locked,
        "python_optional_declarations": optional,
        "tui_lock": tui,
    }


def main(root: Path, argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print dependency graphs")
    parser.add_argument("--require-complete", action="store_true", help="fail if migration blockers remain")
    args = parser.parse_args(argv)
    report = audit(root)
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        core, tui = report["python_core"], report["tui_lock"]
        print("Mojo migration:", "complete" if report["complete"] else "incomplete")
        print("Blockers:", "; ".join(report["blockers"]))
        print(f"Python {core['python']} ({core['platform']}): {len(core['direct'])} direct, "
              f"{len(core['packages'])} reachable including {len(core['missing'])} unresolved")
        locked = report["python_lock"]
        print(f"Python all-platform lock: {len(locked['packages'])} runtime versions including "
              f"{len(locked['groups'])} extras; {len(locked['missing'])} unresolved packages, "
              f"{len(locked['unlocked_groups'])} nonempty extras absent from lock")
        print(f"TUI: {len(tui['workspaces'])} workspaces, {len(tui['packages'])} locked runtime "
              f"snapshots including optional dependencies, {len(tui['missing'])} unresolved")
    return int(args.require_complete and not report["complete"])


if __name__ == "__main__":
    raise SystemExit(main(Path(__file__).resolve().parents[1]))
