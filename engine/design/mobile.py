"""The phone version: an overview screen and one screen for each area, with topics that open and close. One file, no scripts: the screens switch with links (#medical, #nutritional, ...)."""
import functools, re
from . import common as C
from .. import render as R

i = R.inline
FONTS = (("Bricolage Grotesque", "bricolage-grotesque.woff2", "200 800", "normal"), ("DM Sans", "dm-sans.woff2", "100 1000", "normal"), ("DM Sans", "dm-sans-italic.woff2", "100 1000", "italic"))
ICON = {   # line icons from the design (Lucide, ISC license)
    "medical": '<path d="M11 2v2"/><path d="M5 2v2"/><path d="M5 3H4a2 2 0 0 0-2 2v4a6 6 0 0 0 12 0V5a2 2 0 0 0-2-2h-1"/><path d="M8 15a6 6 0 0 0 12 0v-3"/><circle cx="20" cy="10" r="2"/>',
    "nutritional": '<path d="M17 10c.7-.7 1.69 0 2.5 0a2.5 2.5 0 1 0 0-5 .5.5 0 0 1-.5-.5 2.5 2.5 0 1 0-5 0c0 .81.7 1.8 0 2.5l-7 7c-.7.7-1.69 0-2.5 0a2.5 2.5 0 0 0 0 5c.28 0 .5.22.5.5a2.5 2.5 0 1 0 5 0c0-.81-.7-1.8 0-2.5Z"/>',
    "activity": '<path d="M4 16v-2.38C4 11.5 2.97 10.5 3 8c.03-2.72 1.49-6 4.5-6C9.37 2 10 3.8 10 5.5c0 3.11-2 5.66-2 8.68V16a2 2 0 1 1-4 0"/><path d="M20 20v-2.38c0-2.12 1.03-3.12 1-5.62-.03-2.72-1.49-6-4.5-6C14.63 6 14 7.8 14 9.5c0 3.11 2 5.66 2 8.68V20a2 2 0 1 0 4 0"/><path d="M16 17h4"/><path d="M4 13h4"/>',
    "behavioral": '<path d="M15 10V9"/><path d="M16.472 15a6 6 0 0 1-8.943 0"/><path d="M9 10V9"/><circle cx="12" cy="12" r="10"/>',
    "hygiene": '<path d="M10 4 8 6"/><path d="M17 19v2"/><path d="M2 12h20"/><path d="M7 19v2"/><path d="M9 5 7.621 3.621A2.121 2.121 0 0 0 4 5v12a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-5"/>',
    "chev": '<path d="m6 9 6 6 6-6"/>', "go": '<path d="m9 18 6-6-6-6"/>', "back": '<path d="m12 19-7-7 7-7"/><path d="M19 12H5"/>', "next": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>', "yes": '<path d="M20 6 9 17l-5-5"/>', "no": '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
    "bell": '<path d="M10.268 21a2 2 0 0 0 3.464 0"/><path d="M3.262 15.326A1 1 0 0 0 4 17h16a1 1 0 0 0 .74-1.673C19.41 13.956 18 12.499 18 8A6 6 0 0 0 6 8c0 4.499-1.411 5.956-2.738 7.326"/>',
    "ask": '<path d="M2.992 16.342a2 2 0 0 1 .094 1.167l-1.065 3.29a1 1 0 0 0 1.236 1.168l3.413-.998a2 2 0 0 1 1.099.092 10 10 0 1 0-4.777-4.719"/><path d="M9 9.5a3 2.5 0 0 1 6 0c0 2-2 2-3 3.5"/><path d="M12 17h.01"/>',
    "play": '<path d="M9 9.003a1 1 0 0 1 1.517-.859l4.997 2.997a1 1 0 0 1 0 1.718l-4.997 2.997A1 1 0 0 1 9 14.996z"/><circle cx="12" cy="12" r="10"/>',
    "paw": '<circle cx="11" cy="4" r="2"/><circle cx="18" cy="8" r="2"/><circle cx="20" cy="16" r="2"/><path d="M9 10a5 5 0 0 1 5 5v3.5a3.5 3.5 0 0 1-6.84 1.045q-.64-2.065-2.7-2.705A3.5 3.5 0 0 1 5.5 10Z"/>',
    0: '<path d="M12 3v6"/><path d="M16 17a4 4 0 0 0-8 0"/><path d="m19.07 9.93-1.41 1.41"/><path d="M2 17h2"/><path d="M20 17h2"/><path d="M22 21H2"/><path d="m4.93 9.93 1.41 1.41"/><path d="m9 6 3-3 3 3"/>',
    1: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/>',
    2: '<path d="M12 9V3"/><path d="m15 6-3 3-3-3"/><path d="M16 17a4 4 0 0 0-8 0"/><path d="m19.07 9.93-1.41 1.41"/><path d="M2 17h2"/><path d="M20 17h2"/><path d="M22 21H2"/><path d="m4.93 9.93 1.41 1.41"/>',
    3: '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>'}

# Headings over the topics. Dogs and cats follow the design; first match wins, the entry without a pattern takes the rest.
GROUPS = {"medical": [("Vaccines", r"vaccin"), ("Heartworm, fleas and ticks", r"heartworm|flea|tick"), ("Checkups and breed", None), ("Spay or neuter", r"spay|neuter")],
          "nutritional": [("How much to feed", r"daily|weight|how much"), ("What to feed", None), ("Water and treats", r"^(?!trusted).*(water|treat|topper)")], "activity": [("Daily plan", None)],
          "behavioral": [("Training and home", None), ("Toys and gear", r"toys|leash|collar|harness")], "hygiene": [("Grooming and teeth", r"grooming|dental|teeth"), ("Skin, ears and eyes", None)]}
# The other animals: text topics under the first heading, tables under "Quick guides"
OTHER = {"medical": "Health and care", "nutritional": "Food and water", "activity": "Space and exercise", "behavioral": "Behavior and home", "hygiene": "Cleaning and grooming"}
OTHER_HYGIENE = {"fish": "Water and tank care", "reptile": "Heat, light and cleaning", "bird": "Cage and feathers"}


def icon(k, size=22, cls=""):
    return f"<svg{' class=' + cls if cls else ''} width='{size}' height='{size}' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round' aria-hidden='true'>{ICON[k]}</svg>"


@functools.lru_cache(maxsize=None)
def css():
    return C.font_css(*FONTS) + C.text_file("mobile.css")


def shell(title, body):
    return (f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1,viewport-fit=cover'><title>{i(title)}</title><style>{css()}</style></head><body>{body}</body></html>")


def paras(xs):
    return "".join(f"<p>{i(x)}</p>" for x in xs or [])


def dots(xs):
    return "<ul class='dots'>" + "".join(f"<li>{i(x)}</li>" for x in xs) + "</ul>" if xs else ""


def note(x):
    return f"<p class='note'>{i(x)}</p>" if x else ""


def topic(title, body, ico=None, open_=False):
    tile = f"<span class='tile'>{icon(ico, 20)}</span>" if ico else ""
    return f"<details{' open' if open_ else ''}><summary>{tile}<b class='g'>{i(title)}</b>{icon('chev', 22, 'chev')}</summary><div class='in'>{body}</div></details>"


def _plain(x):
    return re.sub(r"\*\*|\{\{\w+\}\}|\]\([^)]*\)|\[", "", str(x))


def table(t):
    """A phone has no room for wide tables, so each kind gets its own list."""
    cols, rows = t["columns"], t["rows"]
    n = len(cols)
    if C.is_versus(cols):
        good = [r[:-1] for r in rows if _plain(r[0]).strip()]
        yes = (f"<div class='kv sm'><p class='hd'><span></span><span>{i(cols[1])}</span></p>" + "".join(f"<p><span>{i(r[0])}</span><b>{i(r[1])}</b></p>" for r in good) + "</div>") if n == 3 else "<ul class='x'>" + "".join(f"<li>{i(r[0])}</li>" for r in good) + "</ul>"
        return (f"<h4 class='gy'>{icon('yes', 20)}{i(cols[0])}</h4>{yes}<h4 class='gn'>{icon('no', 20)}{i(cols[-1])}</h4><ul class='x'>" + "".join(f"<li>{i(r[-1])}</li>" for r in rows if _plain(r[-1]).strip()) + "</ul>")
    longest = max((len(_plain(x)) for r in rows for x in r[1:]), default=0)
    if n == 2 and longest <= 48:
        return f"<div class='kv'><p class='hd'><span>{i(cols[0])}</span><span>{i(cols[1])}</span></p>" + "".join(f"<p><span>{i(r[0])}</span><b>{i(r[1])}</b></p>" for r in rows) + "</div>"
    if n in (3, 4) and longest <= 12:   # a small table of numbers
        return "<table class='nut'><thead><tr>" + "".join(f"<th scope='col'>{i(h)}</th>" for h in cols) + "</tr></thead><tbody>" + "".join(f"<tr><th scope='row'>{i(r[0])}</th>" + "".join(f"<td>{i(x)}</td>" for x in r[1:]) + "</tr>" for r in rows) + "</tbody></table>"
    if cols[0] == "Brand":
        at = next((k for k, h in enumerate(cols) if "/ day" in h), n - 1)
        out = ""
        for r in rows:
            rest = "".join(f"<span><i>{i(h)}</i> {i(x)}</span>" for k, (h, x) in enumerate(zip(cols, r)) if k not in (0, 1, at))
            out += f"<div><p class='t2'><b>{i(_plain(r[0]))}</b><b class='amt'>{i(_plain(r[at]))}</b></p><p>{i(r[1])}</p><p class='mini'>{rest}</p></div>"
        return f"<div class='rows'>{out}</div>"
    if n == 2:
        return "<div class='rows'>" + "".join(f"<div><p class='t'><b>{i(_plain(r[0]) if '](' not in str(r[0]) else r[0])}</b></p><p>{i(r[1])}</p></div>" for r in rows) + "</div>"
    if n == 3 and cols[1] == "How often":
        return "<div class='rows'>" + "".join(f"<div><p class='t'><b>{i(_plain(r[0]))}</b></p><p class='when'>{i(_plain(r[1]))}</p><p>{i(r[2])}</p></div>" for r in rows) + "</div>"
    if len(rows) == 1:
        return "<div class='rows'><div>" + "".join(f"<p class='l'><i>{i(h)}</i>{i(x)}</p>" for h, x in zip(cols, rows[0])) + "</div></div>"
    return "<div class='rows'>" + "".join(f"<div><p class='t'><b>{i(_plain(r[0]))}</b></p>" + "".join(f"<p class='l'><i>{i(h)}</i>{i(x)}</p>" for h, x in zip(cols[1:], r[1:]) if _plain(x).strip()) + "</div>" for r in rows) + "</div>"


def body(k, c, d):
    if k == "feature":
        return paras(c["paras"]) + "".join((f"<h4>{i(t['title'])}</h4>" if t.get("title") else "") + table(t) + note(t.get("note")) for t in c["tables"]) + paras(c["after"])
    if k == "table":
        return note(c.get("intro")) + table(c) + paras(c.get("after")) + note(c.get("note"))
    if k == "day":
        parts, rest = C.day_parts(c)
        return "".join(f"<div class='when-day'>{icon(n, 24)}<p>{i(x)}</p></div>" for n, x in parts) + paras(rest) + note(c.get("note"))
    if k == "recipes":
        return paras(c.get("paras")) + "<div class='rec'>" + "".join(f"<p>{i(x)}</p>" for x in c["bullets"]) + "</div>" + note(c.get("note"))
    return paras(c.get("paras")) + dots(c.get("bullets")) + (table(c["table"]) if c.get("table") else "") + note(c.get("note"))


def grouped(area, blocks, animal):
    its = C.items(blocks)
    if animal not in ("dog", "cat"):
        first = OTHER_HYGIENE.get(animal, OTHER["hygiene"]) if area == "hygiene" else OTHER[area]
        return [(h, x) for h, x in ((first, [z for z in its if z[0] != "table"]), ("Quick guides", [z for z in its if z[0] == "table"])) if x]
    rules, out = GROUPS[area], {h: [] for h, _ in GROUPS[area]}
    rest = next(h for h, p in rules if p is None)
    for k, c in its:
        out[next((h for h, p in rules if p and re.search(p, c["title"], re.I)), rest)].append((k, c))
    return [(h, x) for h, x in out.items() if x]


def ring(score, peer, small=False):
    import math
    full, a = 2 * math.pi * 46, math.radians(peer * 3.6 - 90)
    c = "#219e7a" if score >= 70 else "#f26522"
    mark = "x1='{:.1f}' y1='{:.1f}' x2='{:.1f}' y2='{:.1f}'".format(60 + 38 * math.cos(a), 60 + 38 * math.sin(a), 60 + 55 * math.cos(a), 60 + 55 * math.sin(a))
    svg = (f"<svg viewBox='0 0 120 120' aria-hidden='true'><circle cx='60' cy='60' r='46' fill='#fff' stroke='#cfe3de' stroke-width='10'/><circle cx='60' cy='60' r='46' fill='none' stroke='{c}' stroke-width='10' stroke-linecap='round' "
           f"stroke-dasharray='{full * score / 100:.1f} {full:.1f}' transform='rotate(-90 60 60)'/><line {mark} stroke='#0e203d' stroke-width='3' stroke-linecap='round'/></svg>")
    return f"<div class='rg{' sm' if small else ''}'>{svg}<p><b class='g'>{score}</b>{'' if small else '/ 100'}</p></div>"


def tone(s):
    return "none" if not s else "" if s >= 70 else "mid"


def signs(u):
    """Never folded away when a sign is High or Medium."""
    if not u.get("findings"):
        return ""
    rows = "".join(f"<div><p class='t'><span class='pill {R.PRIORITY[f['band']]}'>{R.PRIORITY[f['band']]}</span><b>{i(f['sign'])}</b></p><p>{i(f['guidance'])}</p><p class='note'>From your answers: {i('; '.join(f['matched']))}</p></div>" for f in u["findings"])
    urgent = any(R.PRIORITY[f["band"]] != "Low" for f in u["findings"])
    return f"<div class='acc{' red' if urgent else ''}'>{topic('Signs to act on', note(R.SIGNS_NOTE) + '<div class=rows>' + rows + '</div>', open_=urgent)}</div>"


def area(n, a, d, copy):
    k, s = a["key"], d["scores"]["areas"].get(a["key"])
    told, cta, rem, ln = (C.find(a["blocks"], x) for x in ("told", "cta", "reminders", "links"))
    tabs = "".join(f"<a href='#{x['key']}'{' class=on aria-current=page' if x['key'] == k else ''}>{icon(x['key'])}<span>{R.TITLES[x['key']]}</span></a>" for x in d["areas"])
    head = (f"<section class='score {tone(s['score'])}'>{ring(s['score'], s['peer'], True)}<div class='sc'><p class='chip'>{s['score']}/100 · {i(s['band'])}</p><p class='why'>Why: {i(a['why'])}</p></div></section>" if s
            else f"<section class='score none'><div class='sc'><p class='chip'>Not scored</p><p class='why'>Why: {i(a['why'])}</p></div></section>")
    facts = "<div class='kv'>" + "".join(f"<p><span>{i(x)}</span><b>{i(y)}</b></p>" for x, y in told["items"]) + "</div>" if told and told["items"] else "<p class='note'>No answers in this area yet.</p>"
    out = (signs(d.get("urgency") or {}) if k == "medical" else "") + "<div class='acc'>" + (topic("About this section", f"<p>{i(a['intro'])}</p>") if a.get("intro") else "") + topic("What you told us", facts) + "</div>"
    for h, its in grouped(k, a["blocks"], copy["animal"]):
        out += f"<h2 class='h'>{i(h)}</h2><div class='acc'>" + "".join(topic(c["title"], body(x, c, d)) for x, c in its) + "</div>"

    def lst(xs):
        return "<ul class='x'>" + "".join("<li>" + (f"<a href='{x['url']}' rel='noopener'>{i(x['name'])}</a>" if x.get("url") else f"{i(x['name'])} <span class='soon'>coming soon</span>") + "</li>" for x in xs) + "</ul>"
    more = (topic("Make it easier on you", f"<p>{i(R.REMIND)}</p>{dots(rem['items'])}", "bell") if rem else "") + (topic("Something specific going on?", f"<p>{i(R.CTA.format(examples=cta['examples'], animal=copy['animal']))}</p>", "ask") if cta else "")
    if ln:
        more += topic("Spencera training videos", lst(ln.get("videos", [])), "play") + topic("Our Trusted & Recommended Brands", note("We use these for our own animals too.") + lst(ln.get("brands", [])), "paw")
    nxt = d["areas"][n]["key"] if n < len(d["areas"]) else None
    btn = f"<a class='btn g' href='#{nxt}'>Next: {R.TITLES[nxt]}{icon('next')}</a>" if nxt else "<a class='btn g' href='#overview'>Back to scorecard</a>"
    return (f"<div class='page' id='{k}'><div class='stick'><div class='bar'><a class='ib' href='#overview' aria-label='Back'>{icon('back', 24)}</a><h1>{n}. {R.TITLES[k]}</h1><span class='name'>{i(d['pet']['name'])}</span></div><nav class='tabs' aria-label='Sections'>{tabs}</nav></div>"
            f"<main>{head}{out}<h2 class='h'>More help</h2><div class='acc blue'>{more}</div>{'' if nxt else footer(d, copy)}</main><div class='cta'>{btn}</div></div>")


def footer(d, copy, sources=True):
    src = d.get("sources") or []
    more = (f"<details><summary>Sources{icon('chev', 20, 'chev')}</summary><ol>" + "".join(f"<li>{i(x)}</li>" for x in src) + "</ol></details>" if src else "") + f"<p>{i(R.COPYRIGHT)}</p>" if sources else ""
    return f"<footer><p>{i(copy['footer'])}</p>{more}<p>Data as of {i(d['data_as_of'])}</p></footer>"


def overview(d, copy):
    pet, sc, u, animal = d["pet"], d["scores"], d.get("urgency") or {}, copy["animal"]
    kind, *rest = pet["subtitle"].split(" · ")
    facts = f"<b class='g'>{i(kind)}</b>" + (f"<span>{i(' · '.join(rest[:-1]))}</span><span>{i(rest[-1])}</span>" if rest else "")
    out = f"<div class='pet'>{C.pet_picture(d, 'av')}<p>{facts}</p></div>"
    have = [a for a in d["areas"] if a["key"] in sc["areas"]]
    if d.get("hide_scores"):
        out += f"<p class='tip'>{i(d['lead'])}</p>"
    else:
        out += (f"<section class='score {tone(sc['overall'])}'>{ring(sc['overall'], sc['peer_overall'])}<div class='sc'><h2>Overall Care Score</h2><p class='chip'>{i(sc['band'])}</p>"
                f"<p class='ref'><i></i>Healthy {animal} of the same age: {sc['peer_overall']} / 100<br>Based on {i(sc['areas_used'])} areas</p></div></section>")
        out += "".join(f"<p class='tip'>{i(x)}</p>" for x in ([d["lead"]] if d.get("lead") else []) + list(pet.get("notes") or []))
    if u.get("findings") and any(R.PRIORITY[f["band"]] != "Low" for f in u["findings"]):
        out += f"<a class='alert' href='#medical'>{icon('alert')}<span><b>There are signs to act on.</b> See them at the top of Medical.</span></a>"
    if u.get("gaps"):
        out += "<div class='acc'>" + topic("Add these for a fuller check", dots(u["gaps"])) + "</div>"
    out += f"<h2 class='h'>{'Areas' if d.get('hide_scores') else chr(87) + 'hat' + chr(39) + 's pulling the score down'}</h2><nav class='areas' aria-label='Areas'>"
    for a in d["areas"]:
        s = sc["areas"].get(a["key"])
        bar = f"<span class='track'><i style='width:{s['score']}%'></i><u style='left:{s['peer']}%'></u></span>" if s else ""
        out += (f"<a href='#{a['key']}' class='{tone(s['score']) if s else 'none'}'><span class='tile'>{icon(a['key'])}</span><span class='col'><span class='r1'><b class='g'>{R.TITLES[a['key']]}</b>{'<b class=' + chr(39) + 'g v' + chr(39) + '>' + str(s['score']) + '</b>' if s else ''}</span>{bar}"
                f"<span class='d'>{'<em>' + i(s['band']) + '</em> · ' if s else ''}{i(a['driver'])}</span></span>{icon('go', 20, 'go')}</a>")
    out += "</nav>"
    if have:
        out += f"<p class='key'><i></i>Healthy {animal}: " + ", ".join(f"{R.TITLES[a['key']]} {sc['areas'][a['key']]['peer']}" for a in have) + "</p>"
    disc = d.get("disclaimer") or []
    if len(disc) > 1:
        out += f"<p class='alert'>{icon('alert')}<span>{i(disc[-1])}</span></p>"
    info = ""
    if have:
        info += topic("How the score works", table({"columns": ["Area", "Share of score"], "rows": [[R.TITLES[a["key"]], f"{sc['areas'][a['key']]['weight']}%"] for a in have]}) + note(copy["score_note"]))
    info += (topic("Before you read this report", paras(disc[:-1] or disc)) if disc else "") + topic(copy["ask_title"], f"<p>{i(copy['ask'])}</p>")
    out += f"<div class='acc'>{info}</div>" + (f"<p class='key'>Illustrative sample: a made-up {animal} and made-up answers</p>" if pet.get("sample") else "")
    first = sc["biggest_gap_area"] if have else d["areas"][0]["key"]
    return (f"<div class='page' id='overview'><div class='top'><p class='wm'><img src='{C.logo()}' alt='Spencera'></p><div class='bar'><h1>Health Scorecard: {i(pet['name'])}</h1></div></div><main>{out}</main>"
            f"<div class='cta'><a class='btn g' href='#{first}'>Start with {R.TITLES[first]}{icon('next')}</a></div></div>")


def emergency(d, copy):
    pet, u = d["pet"], d["urgency"]
    return shell(u["headline"], f"<div class='page only'><section class='em'><p class='wm'><img src='{C.logo()}' alt='Spencera'></p><h1>{i(u['headline'])}</h1><p class='go-now'>{i(u['message'])}</p><p>What you told us: {i('; '.join(u['reported']))}.</p>"
                 f"<h2>{i(u.get('tips_title', 'On the way'))}</h2><ul>" + "".join(f"<li>{i(x)}</li>" for x in u["on_the_way"]) + f"</ul><p>{i(u['resume'])}</p><p class='who'><b>{i(pet['name'])}</b> · {i(pet['subtitle'])}</p></section>{footer(d, copy, sources=False)}</div>")


def page(d):
    copy = R.copy(d)
    if d.get("aborted"):
        return emergency(d, copy)
    return shell(f"Health Scorecard: {d['pet']['name']}", overview(d, copy) + "".join(area(n, a, d, copy) for n, a in enumerate(d["areas"], 1)))
