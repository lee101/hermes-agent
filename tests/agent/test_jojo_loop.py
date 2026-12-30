import random
from types import SimpleNamespace

import pytest

from agent import conversation_loop as loop
from agent.jojo_loop import native, policy


def test_overlap_against_python(monkeypatch):
    if native.kernels() is None:
        pytest.skip("build turn_v1.so for native comparison")
    rng = random.Random(717)
    for n in (32, 33, 47, 48, 63, 64, 65, 95, 96, 512, 4096):
        for alphabet in ("a", "ab", "a\x00B", "🌲\x00ñあ\ud800"):
            pattern = "".join(rng.choices(alphabet, k=n))
            for k in (0, 1, 31, 32, n - 1, n):
                previous = "header" * n + pattern[:k]
                with monkeypatch.context() as patch:
                    patch.setattr(native, "kernels", lambda: None)
                    expected = loop._continuation_overlap_length(previous, pattern)
                assert native.overlap_length(previous, pattern, 32) == expected


def test_ascii_kmp_parity_with_legacy_and_exact_slice_boundaries(monkeypatch):
    loaded = native.kernels()
    if not loaded or not loaded[1].ascii:
        pytest.skip("build turn_v1.so with the ASCII KMP specialization")
    _, kmp, _ = loaded
    for char in ("x", "\x00"):
        left = char * 65538
        right = char * 32769 + "!" + char * 32768
        assert native.overlap_length(left, right, 32) == 32769
        with monkeypatch.context() as patch:
            patch.setattr(kmp, "ascii", None)
            assert native.overlap_length(left, right, 32) == 32769
    for body in ("a" * 32, "\x00🙃" * 16):
        assert native.overlap_length(body, body + "extra", 32) == 32
        assert native.overlap_length("extra" + body, body, 32) == 32
        assert native.overlap_length(body, body, 33) is None


def test_periodic_overlap_uses_bounded_kmp_and_supports_legacy_library(monkeypatch):
    loaded = native.kernels()
    if loaded is None or loaded[2] is None:
        pytest.skip("build turn_v1.so with the direct overlap kernel")
    advance, kmp, direct = loaded
    previous = "a" * 4096
    pattern = "a" * 2048 + "b" + "a" * 2047
    assert direct(previous.encode(), pattern.encode(), 4096, 32, 1) == -1
    assert native.overlap_length(previous, pattern, 32) == 2048
    monkeypatch.setattr(native, "kernels", lambda: (advance, kmp, None))
    assert native.overlap_length(previous, pattern, 32) == 2048
    assert native.overlap_length("a" * 64 + "🌲" * 32, "🌲" * 32 + "b" * 64, 32) == 32


@pytest.mark.parametrize("compiled", [False, True])
def test_turn_graph_preserves_call_order_and_boundaries(monkeypatch, compiled):
    if not compiled:
        monkeypatch.setattr(native, "kernels", lambda: None)
    elif native.kernels() is None:
        pytest.skip("build turn_v1.so for native comparison")
    agent = SimpleNamespace(_api_max_retries=2)
    state = SimpleNamespace(api_call_count=0, turn_id="t")
    calls = []
    requests = []
    result = {"done": True}

    def phase(fn, owner, current, **kwargs):
        assert owner is agent and current is state
        calls.append(fn)
        if fn is loop.begin_iteration:
            state.api_call_count += 1
        if fn is loop.run_preflight_gate and state.api_call_count == 1:
            return SimpleNamespace(action="continue")
        if fn is loop.normalize_model_response:
            state.assistant_message = SimpleNamespace(tool_calls=state.api_call_count == 2)
        if fn is loop.run_tool_round:
            raise ValueError("tool failed")
        if fn is loop.handle_outer_loop_error:
            assert str(kwargs["e"]) == "tool failed"
            return SimpleNamespace(action="continue")
        if fn is loop.finish_text_response:
            return SimpleNamespace(action="return", result=result)
        return SimpleNamespace(action="next")

    monkeypatch.setattr(loop, "_run_phase", phase)
    monkeypatch.setattr(loop, "allows_another_model_call", lambda owner, count: count < 3)
    monkeypatch.setattr(loop, "_run_api_retry_loop", lambda owner, s: requests.append(s.api_request_id))
    assert loop._drive_iterations(agent, state) == (True, result)
    assert requests == ["t:api:2", "t:api:3"]
    assert calls.count(loop.run_tool_round) == calls.count(loop.handle_outer_loop_error) == 1
    assert calls[-1] is loop.finish_text_response
    assert loop._drive_iterations(agent, state) == (False, None)


def test_stale_graph_is_not_trusted(monkeypatch):
    # Exercise a stale policy without replacing any file on disk.
    if native.kernels() is None:
        pytest.skip("build turn_v1.so for native comparison")
    with monkeypatch.context() as patch:
        patch.setattr(policy, "advance", lambda phase, event: policy.RETURN)
        native.kernels.cache_clear()
        assert native.transition() is policy.advance
    native.kernels.cache_clear()
