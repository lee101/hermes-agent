"""Hermes compaction policy must not change when native budgets are available."""

import random

import pytest

from agent.compaction import media, policy
from agent.jojo_compression import native


def test_compaction_budget_fallback(monkeypatch):
    monkeypatch.setattr(native, "_library", lambda: None)
    assert policy.compute_threshold(32000, 0.5) == 27200
    assert policy.compute_tail_budget(32000, 12000) == 6000
    message = {"content": [{"type": "image_url", "image_url": {"url": "data:" + "x" * 499995}}]}
    assert media.compute_payload_image_target_bytes([message], total_serialized_bytes=600000) == 225000


def test_native_context_windows(monkeypatch):
    if not native.available():
        pytest.skip("build agent/jojo_compression/budgets_v1.so first")
    rng = random.Random(47)
    windows = [0, 1, 2, 31999, 64000, 64001, 1000000, 1 << 52]
    windows.extend(rng.randint(1, 2000000) for _ in range(1000))

    def plans():
        for window in windows:
            for ratio in (0.0, 0.25, 0.50, 0.75, 0.85, 1.0):
                trigger = policy.compute_threshold(window, ratio)
                yield trigger, policy.compute_tail_budget(window, trigger)

    with monkeypatch.context() as patch:
        patch.setattr(native, "_library", lambda: None)
        expected = list(plans())
    assert list(plans()) == expected
    assert native.threshold(1 << 62, 0.5, 64000, 0.85) is None
    assert native.threshold(1000, float("nan"), 64000, 0.85) is None


def test_native_image_budget(monkeypatch):
    if not native.available():
        pytest.skip("build agent/jojo_compression/budgets_v1.so first")
    rng = random.Random(413)
    sizes = [[65536], [262143], [262144], [100, 2300000, 1000], [6000000] * 4]
    sizes.extend([rng.randint(1, 5000000) for _ in range(rng.randint(1, 16))] for _ in range(120))
    # The planner sees only len(url); avoid allocating large image payloads.
    monkeypatch.setattr(media, "_iter_data_url_parts", lambda ns: ((0, i, range(n)) for i, n in enumerate(ns)))

    def targets():
        for lengths in sizes:
            for other in (0, 61000, 1048575, 8000000):
                for error in ("", "payload exceeds 64 KiB", "limit 1 MiB", "limit 10 MB"):
                    for aggressive in (True, False):
                        yield media.compute_payload_image_target_bytes(
                            lengths, total_serialized_bytes=sum(lengths) + other,
                            error_msg=error, aggressive=aggressive,
                        )

    with monkeypatch.context() as patch:
        patch.setattr(native, "_library", lambda: None)
        expected = list(targets())
    assert list(targets()) == expected


def test_native_unsorted_target(monkeypatch):
    if not hasattr(native._library(), "jojo_image_target_v2"):
        pytest.skip("build the unsorted budgeting kernel first")
    rng = random.Random(117)
    monkeypatch.setattr(media, "_iter_data_url_parts", lambda ns: ((0, i, range(n)) for i, n in enumerate(ns)))
    for n in (2, 31, 32, 33, 256, 4096, 65536):
        sizes = [rng.randrange(1, 1 << rng.randrange(4, 26)) for _ in range(n)]
        # One huge image amid many tiny parts exercises redistribution.
        sizes[n // 2] = 1 << 34
        for items in (sizes, sorted(sizes), sizes[::-1]):
            before = items.copy()
            kwargs = dict(total_serialized_bytes=sum(items) + 91, error_msg="limit 10 MB")
            with monkeypatch.context() as patch:
                patch.setattr(native, "_library", lambda: None)
                expected = media.compute_payload_image_target_bytes(items, **kwargs)
            assert media.compute_payload_image_target_bytes(items, **kwargs) == expected
            assert items == before
