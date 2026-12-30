"""Compare the optional Jojo kernels to the actual Python catalog contract."""
import random
import string

import pytest

from tools import tool_search_catalog as catalog
from tools.jojo import native


def test_catalog_fallback(monkeypatch):
    monkeypatch.setattr(native, "_kernels", lambda: None)
    assert catalog._stem("relationally") == "relat"
    assert catalog._words("parseHTTP2Server_v3") == ["parse", "http2", "server", "v3"]
    assert catalog._first_sentence("  Use\te.g.  one!  Next. ") == "Use e.g. one!"
    assert catalog._words("İtem Key") == ["i", "tem", "key"]


def test_english_matches_snowball():
    import snowballstemmer

    if native.english("skies") is None:
        pytest.skip("build tools/jojo/catalog_v1.so with English support")
    oracle = snowballstemmer.stemmer("english")
    for invalid in ("", "x\x00y", "WORD", "can't", "déjà", "x" * (2**20 + 1)):
        assert native.english(invalid) is None
    roots = (
        "skies skis sky dying news ugly singly bias andes atlas gently only cosmos howe "
        "inning herring outings proceed succeed exceed lying added hoping earring "
        "gener commun arsen past inter later organ emerg univers pasting "
        "abc123xy yyyy feed ties caresses filing agreed enjoyment relational"
    ).split()
    suffixes = (
        "s ss ies ied ed eed eedly edly ing ingly y li tional ational ization ize "
        "alism ogist ogi fulness ousness iviti biliti iciti ement ment ative "
        "ion izer abli bli enci icate ly ous er ness able lessli fulli"
    ).split()
    rng = random.Random(7)
    words = roots + [root + end for root in roots for end in suffixes]
    words.extend("".join(rng.choices(string.ascii_lowercase + string.digits,
                                     k=rng.randrange(1, 18))) + rng.choice(suffixes)
                 for _ in range(2000))
    words.extend("a" * n + "ingly" for n in (506, 507, 508, 4096))
    for word in words:
        assert native.english(word) == oracle.stemWord(word), word


def test_catalog_native_equivalence(monkeypatch):
    if native._kernels() is None:
        pytest.skip("build tools/jojo/catalog_v1.so first")
    rng = random.Random(101)
    samples = [
        "parseHTTP2Server_v3", "ABCDEFg", "aB9C", "a\x00B", "A" * 8192,
        "aB" * 4096, "e.g. i.e. etc. Last? More", "foo_etc. More",
        "etc! More.", "etc? More.", "hello\x1f   world!\tMore",
        "".join(map(chr, range(128))),
    ]
    alphabet = string.ascii_letters + string.digits + " \n_!?...\t\r\x00\x1c"
    samples.extend("".join(rng.choices(alphabet, k=rng.randrange(1, 512))) for _ in range(1000))
    # Exercise transitions into and out of vector blocks and the scalar tail,
    # including spaces spanning a block boundary and acronyms next to digits.
    for width in (8, 16, 32, 64, 128, 256, 512):
        for offset in (-1, 0, 1):
            prefix = "a" * (width + offset)
            for seam in (" ", "  ", "_", "HTTP2Server", "ABC", "e.g. ", "\x1c", ". ", "a? "):
                samples.append(prefix + seam + "b" * 128 + "  ")
            samples.append("   " + prefix + "  Good. Next?")
    with monkeypatch.context() as patch:
        patch.setattr(native, "_kernels", lambda: None)
        expected = [(catalog._words(s), catalog._first_sentence(s)) for s in samples]
    for text, (words, sentence) in zip(samples, expected):
        assert native.normalize(text, sentence=False) == " ".join(words)
        assert native.normalize(text, sentence=True) == sentence
    assert native.normalize("Kelvin", sentence=False) is None


def test_layout_matches_python_for_each_budget(monkeypatch):
    if native._kernels() is None:
        pytest.skip("build tools/jojo/catalog_v1.so first")
    monkeypatch.setattr(catalog, "hidden_declared_sources", list)
    monkeypatch.setattr(catalog, "_classify_source", lambda name: ("mcp", name.split("__")[0]))
    defs = [
        {"function": {"name": f"service{i}__read_item_{j}", "description": "A long résumé for this action."}}
        for i, size in enumerate([5, 8, 13, 13, 40]) for j in range(size)
    ]

    def layouts():
        return [catalog.build_catalog_listing_with_form(defs, max_tokens=n) for n in range(0, 1300, 3)]

    with monkeypatch.context() as patch:
        patch.setattr(native, "_kernels", lambda: None)
        expected = layouts()
    assert {form for _, form in expected} == {"none", "groups", "mixed", "names", "full"}
    assert layouts() == expected


def test_rank_matches_python_for_anchored_personal_and_unknown_terms(monkeypatch):
    if native._kernels() is None:
        pytest.skip("build tools/jojo/catalog_v1.so first")
    assert native._kernels()[3] is not None
    rng = random.Random(3329)
    words = "list show fetch get post send delete create files issues tags tickets own publish find calendar".split()
    entries = []
    for i in range(80):
        name = "_".join(rng.sample(words, 2)) + f"_{i}"
        desc = " ".join(rng.sample(words, 4))
        schema = {"function": {"name": name, "description": desc}}
        entries.append(catalog.CatalogEntry(name, desc, schema, "mcp" if i % 2 else "plugin", "tasks",
                                            search_hint=" ".join(rng.sample(words, 3))))
    queries = [{"my", "list", "files"}, {"create", "unknown", "issues"}, {"files"}, {"fetch", "list"}]
    queries.extend(set(rng.sample(words + ["my", "unknown"], rng.randint(1, 8))) for _ in range(80))
    cases = [(query, anchored) for query in queries for anchored in (False, True)]
    with monkeypatch.context() as patch:
        patch.setattr(native, "_kernels", lambda: None)
        expected = [catalog._rank(entries, query, anchored) for query, anchored in cases]
    monkeypatch.setattr(catalog, "_score", lambda *args: pytest.fail("unexpected Python fallback"))
    for (query, anchored), hits in zip(cases, expected):
        assert catalog._rank(entries, query, anchored) == hits
