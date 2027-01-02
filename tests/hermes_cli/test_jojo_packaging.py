"""Compare the real plugin dependency walk with and without the optional kernel."""

from unittest.mock import patch

import pytest
from packaging import utils

from hermes_cli import jojo_packaging as native, plugins_loader


def test_plugin_extra_cycle(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(tmp_path))
    for name, dep in (("alpha", "jojo_test_beta[Other.Extra]; extra == 'x-y'"),
                      ("beta", "jojo-test-alpha[x-y]; extra == 'other-extra'")):
        info = tmp_path / f"jojo_test_{name}-1.0.dist-info"
        info.mkdir()
        metadata = info / "METADATA"
        metadata.write_text(
            f"Metadata-Version: 2.1\nName: jojo-test-{name}\nVersion: 1.0\nRequires-Dist: {dep}\n"
        )
    req = "Jojo_..Test_Alpha[X.._Y,x-y]<2"
    requirements = (req, "jojo-test-alpha>=2", "jojo-test-alpha")

    def probe():
        walked = set()
        ok = plugins_loader._dist_installed(req, [str(tmp_path)], walked)
        return ok, walked, plugins_loader.unsatisfied_python_requirements(requirements)

    fn = native._kernel()
    for missing in (False, True):
        if missing:
            with metadata.open("a") as stream:
                stream.write("Requires-Dist: jojo-test-absent; extra == 'other-extra'\n")
        with patch.object(native, "_kernel", return_value=None):
            expected = probe()
        assert expected == (
            not missing,
            {("jojo-test-alpha", "x-y"), ("jojo-test-beta", "other-extra")},
            list(requirements[:2] if missing else requirements[1:2]),
        )
        if fn is None:
            with patch.object(utils, "canonicalize_name", wraps=utils.canonicalize_name) as fallback:
                assert probe() == expected
                fallback.assert_any_call("X.._Y")
        else:
            with patch.object(native, "_kernel") as load, patch.object(
                utils, "canonicalize_name", side_effect=AssertionError("unexpected Python normalization")
            ):
                load.return_value.side_effect = fn
                assert probe() == expected
                assert any(call.args[0] == b"X.._Y" for call in load.return_value.call_args_list)


def test_name_abi():
    if native._kernel() is None:
        pytest.skip("optional packaging kernel not built")
    reference = utils.canonicalize_name
    with patch.object(utils, "canonicalize_name", side_effect=AssertionError("unexpected fallback")):
        for name in ("", "X._-Y", "A\0B", "Z" * 65536):
            assert native.canonicalize_name(name) == reference(name)
    for name in ("é.A", "B" * 65537):
        assert native.canonicalize_name(name) == reference(name)
