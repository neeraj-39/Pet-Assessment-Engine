"""What owners see, for every animal: no verdict on the first page, and High / Medium / Low instead of the internal U1-U5."""
import datetime, glob, html, importlib, inspect, json, os, re

import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..", "examples")
FILES = sorted(glob.glob(ROOT + "/*.json") + glob.glob(ROOT + "/*/*.json"))
LEVEL = {"U1": "High", "U2": "High", "U3": "Medium", "U4": "Low", "U5": "Low"}


def run(path, **over):
    sp = os.path.basename(os.path.dirname(path))
    sp = "dog" if sp == "examples" else sp
    m = importlib.import_module("engine.report" if sp == "dog" else f"engine.{sp.replace('-', '_')}.report")
    kw = {"allow_web": False} if "allow_web" in inspect.signature(m.build).parameters else {}
    r = m.build(dict(json.load(open(path, encoding="utf-8")), **over), now=datetime.datetime(2026, 12, 30, 16), **kw)
    return r, m.to_html(r)


def plain(h):
    return html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(style|script)>.*?</\1>", "", h, flags=re.S)))


@pytest.mark.parametrize("path", FILES, ids=lambda p: os.path.relpath(p, ROOT))
def test_owner_view(path):
    r, h = run(path)
    t = plain(h)
    assert not re.search(r"\bU[1-5]\b", t) and "verdict" not in t.lower()
    fs = r["content"]["urgency"]["findings"]
    if r["aborted"]:
        assert r["content"]["urgency"]["headline"] in t                        # the emergency page is still the whole report
        return
    first, medical = h.split("<h2>1. Medical</h2>")
    medical = medical.split("<h2>2. Nutritional</h2>")[0]
    assert "Signs to act on" not in first and medical.count("Signs to act on") == bool(fs)
    got = re.findall(r"class='bandpill'[^>]*>([^<]+)</span></td><td>(.*?)</td>", medical)
    assert [(a, html.unescape(b)) for a, b in got] == [(LEVEL[f["band"]], f["sign"]) for f in fs]                                # every sign is kept, most urgent first


def test_urgent_signs_are_never_folded_away():
    dog = os.path.join(ROOT, "milo-answers.json")
    for over, opened in (({"concerns": ["Limping"]}, True), ({}, False)):
        r, h = run(dog, sample=False, **over)
        assert r["content"]["collapsible"] and not r["content"]["pet"].get("sample")
        assert ("<details class='sec' open" in h.split("<h2>1. Medical</h2>")[0]) == opened


def test_command_line_shows_no_internal_codes(capsys, tmp_path):
    from engine.__main__ import main
    main(["--answers", os.path.join(ROOT, "bird", "captain-answers.json"), "--out", str(tmp_path / "x.html")])
    out = capsys.readouterr().out
    assert "High: Beak" in out and not re.search(r"\bU[1-5]\b|Verdict", out)
