"""What owners see, for every animal, in the full report and the phone version: High / Medium / Low instead of the internal U1-U5, no verdict on the first page, and none of our internal words."""
import copy, datetime, glob, html, importlib, inspect, json, os, re

import pytest

from engine import intake, render

ROOT = os.path.join(os.path.dirname(__file__), "..", "examples")
FILES = sorted(glob.glob(ROOT + "/*/*.json"))
LEVEL = {"U1": "High", "U2": "High", "U3": "Medium", "U4": "Low", "U5": "Low"}
VIEWS = ("web", "mobile")

# Words that belong to our files and reviews. If this fails, reword the text; don't shorten the list.
INTERNAL = [r"\bU[1-5]\b", r"verdict", r"read status", r"page opened", r"search extract", r"comments read", r"\bchecked 20\d\d-", r"logic document", r"clinical review", r"\bv\d+\.\d+ ?(baseline|\()", r"\binternal (draft|only)", r"not yet reviewed",
            r"\bpending", r"vet[- ]panel", r"sign-off", r"before launch", r"paid placement", r"\bour draft\b", r"spencera proposal", r"\bproposed (value|range|number)", r"\brubric", r"\baborted?\b", r"\bVALIDATE\b", r"\bTODO\b", r"healthy peer", r"main driver",
            r"chougule", r"\bdr\.? anil\b", r"abhishek", r"neeraj", r"nikhil", r"kitty sample", r"\{\{|\}\}", r"\*\*", r"engine/", r"\b(dog|cat)-breeds?\b", r"reference for a specific claim"]


def build(path, **over):
    sp = os.path.basename(os.path.dirname(path))
    m = importlib.import_module(f"engine.{sp.replace('-', '_')}.report")
    kw = {"allow_web": False} if "allow_web" in inspect.signature(m.build).parameters else {}
    return m.build(dict(json.load(open(path, encoding="utf-8")), **over), now=datetime.datetime(2026, 12, 30, 16), **kw)


def plain(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(style|script|svg)\b.*?</\1>", " ", h, flags=re.S))))


def hidden(h):
    """Text that isn't on the page itself but still reaches the browser: labels, descriptions, class names, comments."""
    h = re.sub(r"<(style|script|svg)\b.*?</\1>|src='data:[^']*'", " ", h, flags=re.S)
    return " ".join(re.findall(r"<!--.*?-->", h, re.S) + re.findall(r"(?:class|id|alt|title|aria-label)=[\"']?([^\"'>]*)", h))


def check_words(t, where):
    for w in INTERNAL:
        m = re.search(w, t, 0 if re.search(r"U\[|VALIDATE|TODO", w) else re.I)
        assert not m, (where, w, t[max(0, m.start() - 70):m.end() + 50])


@pytest.mark.parametrize("path", FILES, ids=lambda p: os.path.relpath(p, ROOT))
def test_owner_view(path):
    r = build(path)
    fs, pages = r["content"]["urgency"]["findings"], {v: render.render(r["content"], v) for v in VIEWS}
    for v, h in pages.items():
        check_words(plain(h), v)
        check_words(hidden(h), v + ", hidden text")
    for v, h in pages.items():
        t = plain(h)
        if r["aborted"]:
            assert r["content"]["urgency"]["headline"] in t and "Overall Care Score" not in t             # the emergency page is still the whole report
            continue
        first, medical = h.split("id='medical'", 1)
        medical = medical.split("id='nutritional'")[0]
        assert "<h3>Signs to act on" not in first and medical.count(">Signs to act on<") == bool(fs)
        got = [html.unescape(x) for x in re.findall(r"class='pill (\w+)'", medical)]
        assert got == [LEVEL[f["band"]] for f in fs] and all(render.inline(f["sign"]) in medical for f in fs)  # every sign is kept, most urgent first
        for a in r["content"]["areas"]:                                                                       # nothing from the rules is lost in the layout
            for b in a["blocks"]:
                for title in [c["title"] for c in b.get("cards", [])] + ([b["title"]] if b["type"] in ("table", "feature") else []):
                    assert render.inline(title) in h, (v, a["key"], title)


@pytest.mark.parametrize("path", [p for p in FILES if os.path.basename(p).split("-")[0] in ("milo", "kitty", "duke", "clover", "pepper", "nibbles", "kiwi", "ruby", "bandit", "pippin", "remy", "poppy", "pebble", "spike")], ids=lambda p: os.path.relpath(p, ROOT))
def test_no_internal_words_whatever_the_owner_picks(path):
    """One answer changed at a time, for every multiple-choice question."""
    sp = os.path.basename(os.path.dirname(path))
    inputs, base = importlib.import_module(f"engine.{sp.replace('-', '_')}.inputs"), json.load(open(path, encoding="utf-8"))
    n = 0
    for f in inputs.FIELDS:
        if f["type"] not in ("single", "multi") or f["id"] in ("species", "horse_type"):
            continue
        opts = inputs.options(f, base) if f.get("options_fn") else f["options"]
        for o in opts:
            r = build(path, **{f["id"]: [o] if f["type"] == "multi" else o})
            text = json.dumps({k: v for k, v in r["content"].items() if k in ("disclaimer", "lead", "pet", "areas", "sources")}, ensure_ascii=False)
            shown = re.sub(r"\{\{(red|blue)\}\}|\*\*|\[|\]\([^)]*\)", "", re.sub(r'"sources": \[[^\]]*\](?=[,}] ?"?\w*"?:?)', "", text))
            check_words(re.sub(r"\{\{|\}\}", "", shown), (f["id"], o))
            n += 1
    assert n > 30


@pytest.mark.parametrize("animal", intake.ANIMALS)
def test_questions_have_no_internal_words(animal):
    inputs = importlib.import_module(f"engine.{animal.lower().replace(' ', '_')}.inputs")
    for f in inputs.FIELDS:
        check_words(" ".join([f["label"], f.get("help") or ""] + [str(o) for o in f.get("options") or []]), f["id"])
    pictures = [f["picture"] for f in inputs.FIELDS if f.get("picture")]
    assert all(os.path.isfile(os.path.join(ROOT, "..", p)) for p in pictures) and bool(pictures) == (animal in ("Cat", "Rabbit", "Guinea pig", "Hamster"))


def test_urgent_signs_are_never_folded_away():
    for over, opened in (({"concerns": ["Limping"]}, True), ({}, False)):
        h = render.render(build(os.path.join(ROOT, "dog", "milo-answers.json"), **over)["content"], "mobile")
        assert bool(re.search(r"<details open><summary><b class='g'>Signs to act on", h)) == opened
        assert ("There are signs to act on" in h) == opened


def test_photo_or_drawing_on_the_cover(tmp_path):
    c = build(os.path.join(ROOT, "dog", "milo-answers.json"))["content"]
    photo = tmp_path / "pet.jpg"
    photo.write_bytes(b"\xff\xd8\xff\xe0 test")
    for v in VIEWS:
        assert "Photo of Milo" not in render.render(c, v)
        assert "alt='Photo of Milo'" in render.render(dict(c, pet=dict(c["pet"], photo=str(photo))), v)
    other = tmp_path / "notes.txt"
    other.write_text("not a picture")
    with pytest.raises(ValueError):
        render.render(dict(c, pet=dict(c["pet"], photo=str(other))))


def test_text_from_the_owner_is_shown_as_text():
    c = copy.deepcopy(build(os.path.join(ROOT, "dog", "milo-answers.json"), pet_name="<img src=x onerror=alert(1)>'\"")["content"])
    for v in VIEWS:
        assert "<img src=x" not in render.render(c, v)


def test_reports_need_no_internet():
    """Fonts, logo and drawings are inside the file; only links the owner can tap go out."""
    h = "".join(render.render(build(p)["content"], v) for p in FILES[:3] for v in VIEWS)
    assert not re.search(r"(src|srcset)=['\"]?https?:|url\(['\"]?https?:|<link|@import|<script", h)


def test_command_line_shows_no_internal_codes(capsys, tmp_path):
    from engine.__main__ import main
    main(["--answers", os.path.join(ROOT, "bird", "captain-answers.json"), "--out", str(tmp_path / "x.html")])
    out = capsys.readouterr().out
    assert "High: Beak" in out and not re.search(r"\bU[1-5]\b|Verdict", out)
    assert (tmp_path / "x.html").exists() and (tmp_path / "x-mobile.html").exists()
