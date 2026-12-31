"""The full report: one long page for a computer screen, a tablet or a PDF. Content rules are in the animal folders; this file only lays the content out."""
import functools
from . import common as C
from .. import render as R

i = R.inline
FONTS = (("Caprasimo", "caprasimo.woff2", 400, "normal"), ("Figtree", "figtree.woff2", "300 900", "normal"), ("Source Serif 4", "source-serif-4.woff2", "200 900", "normal"), ("Source Serif 4", "source-serif-4-italic.woff2", "200 900", "italic"))
SUN = [("#ff8a3c", 62, "#8fc78c"), ("#fff", 30, "#4bab66"), ("#ff8a3c", 58, "#6b3fa3"), ("#fff6d6", 32, "#4a3a8c")]   # morning, midday, evening, night: sun or moon, its height, the hill


@functools.lru_cache(maxsize=None)
def css():
    return C.font_css(*FONTS) + C.text_file("web.css")


def shell(title, body):
    return (f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{i(title)}</title><style>{css()}</style></head><body>{body}</body></html>")


def paras(xs, cap=False):
    """cap: a large first letter, when the first paragraph is long enough to wrap around it."""
    return "".join(f"<p{' class=dc' if cap and n == 0 and len(x) > 95 and x.lstrip('*')[:1].isalpha() else ''}>{i(x)}</p>" for n, x in enumerate(xs or []))


def bullets(xs):
    return "<ul>" + "".join(f"<li>{i(x)}</li>" for x in xs) + "</ul>" if xs else ""


def note(x):
    return f"<p class='note'>{i(x)}</p>" if x else ""


def table(t, cls=""):
    cols, versus = t["columns"], C.is_versus(t["columns"])
    head = "".join(f"<th scope='col' style='width:{w}%'>{i(h)}</th>" for h, w in zip(cols, C.column_widths(t)))
    rows = ""
    for r in t["rows"]:
        cells = [i(x) for x in r]
        if versus:
            icon = C.food_icon(str(r[0]))
            if icon:
                cells[0] = f"<div class='fd'>{icon}<span>{cells[0]}</span></div>"
            rows += "<tr>" + "".join(f"<td>{x}</td>" for x in cells) + "</tr>"
        else:
            rows += f"<tr><th scope='row'>{cells[0]}</th>" + "".join(f"<td>{x}</td>" for x in cells[1:]) + "</tr>"
    return f"<div class='tw'><table class='t{' vs' if versus else ''}{cls}'><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>"


def article(c, d, cap=False):
    fig = C.figures(c, d)
    big = "<p class='fig'>" + "".join(f"<span><b>{a}</b> {b}</span>" for a, b in fig) + "</p>" if fig else ""
    return f"<article><h3>{i(c['title'])}</h3>{big}{paras(c.get('paras'), cap and not fig)}{bullets(c.get('bullets'))}{note(c.get('note'))}</article>"


def aside(c):
    return f"<aside class='side'><h3>{i(c['title'])}</h3>{paras(c.get('paras'))}{bullets(c.get('bullets'))}{table(c['table']) if c.get('table') else ''}{note(c.get('note'))}</aside>"


def table_section(t):
    lead = f"<div class='lead'>{note(t['intro'])}</div>" if t.get("intro") else ""
    if t["columns"][0] == "Step":   # numbered steps become cards
        body = "<div class='steps'>" + "".join("<div>" + "".join(f"<p class='s{min(n, 2)}'><small>{i(h)}</small>{i(x)}</p>" for n, (h, x) in enumerate(zip(t["columns"], r))) + "</div>" for r in t["rows"]) + "</div>"
    else:
        body = table(t)
    after = f"<div class='cols'>{paras(t['after'])}</div>" if t.get("after") else ""
    return f"<section class='wide'><h3>{i(t['title'])}</h3>{lead}{body}{after}{note(t.get('note'))}</section>"


def feature(b):
    tables = "".join(f"<div class='brk'>{'<h4>' + i(t['title']) + '</h4>' if t.get('title') else ''}{table(t)}{note(t.get('note'))}</div>" for t in b["tables"])
    return f"<section class='long'><div class='in'><h3>{i(b['title'])}</h3><div class='two'>{paras(b['paras'])}{tables}{paras(b['after'])}</div></div></section>"


def day(c):
    parts, rest = C.day_parts(c)
    out = ""
    for k, x in parts:
        sun, y, hill = SUN[k]
        out += f"<div class='d{k}'><svg viewBox='0 0 120 70' aria-hidden='true' preserveAspectRatio='xMidYMid slice'><circle cx='60' cy='{y}' r='22' fill='{sun}'/><path d='M0 62Q60 48 120 62V72H0Z' fill='{hill}'/></svg><p>{i(x)}</p></div>"
    return f"<section class='wide'><h3>{i(c['title'])}</h3><div class='day'>{out}</div>{paras(rest)}{note(c.get('note'))}</section>"


def strip(c):
    text = f"{paras(c.get('paras'))}{bullets(c.get('bullets'))}{table(c['table']) if c.get('table') else ''}{note(c.get('note'))}"
    size = sum(len(x) for x in (c.get("paras") or []) + (c.get("bullets") or []))
    return f"<section class='strip'><h3>{i(c['title'])}</h3><div{' class=two' if size > 330 and not c.get('table') else ''}>{text}</div></section>"


def flow(cards, d, cap):
    if not cards:
        return ""
    if len(cards) == 1:
        return strip(cards[0])
    if len(cards) > 5:
        half = -(-len(cards) // 2)
        return flow(cards[:half], d, cap) + flow(cards[half:], d, False)
    return f"<section class='wide flow {'pair' if len(cards) == 2 else 'three'}'>" + "".join(article(c, d, cap and n == 0) for n, c in enumerate(cards)) + "</section>"


def content(blocks, d):
    """Text cards flow in columns; a side card (watch list, kit, small table) sits next to the two or three text cards around it."""
    out, wait, todo = [], [], C.items(blocks)
    fresh = lambda: not out   # the large first letter is only for the first text of an area

    def flush():
        if wait:
            out.append(flow(wait[:], d, fresh()))
            wait.clear()

    while todo:
        k, c = todo.pop(0)
        if k == "text":
            wait.append(c)
            continue
        if k == "side":
            while len(wait) < 2 and todo and todo[0][0] == "text" and not (len(todo) > 1 and todo[1][0] == "side"):
                wait.append(todo.pop(0)[1])
            if not wait:
                out.append(strip(c))
                continue
            keep = wait[-3:] if len(wait) > 4 else wait[:]
            first = wait[:len(wait) - len(keep)]
            if first:
                out.append(flow(first, d, fresh()))
            cap = fresh()
            out.append(f"<section class='wide split'><div class='flow{' two' if len(keep) > 1 else ''}'>" + "".join(article(x, d, cap and n == 0) for n, x in enumerate(keep)) + f"</div>{aside(c)}</section>")
            wait.clear()
            continue
        flush()
        if k == "table":
            out.append(table_section(c))
        elif k == "feature":
            out.append(feature(c))
        elif k == "day":
            out.append(day(c))
        elif k == "water":
            out.append(f"<section class='water'><div class='in'><h3>{i(c['title'])}</h3><div class='three'>{paras(c['paras'])}{bullets(c.get('bullets'))}</div>{note(c.get('note'))}</div></section>")
        elif k == "recipes":
            out.append(f"<section class='recipes'><div class='in'><h3>{i(c['title'])}</h3>{paras(c.get('paras'))}<div class='cards'>" + "".join(f"<article>{i(x)}</article>" for x in c["bullets"]) + f"</div>{note(c.get('note'))}</div></section>")
        elif k == "text+table":
            out.append(f"<section class='wide split'><div><h3>{i(c['title'])}</h3><div class='two'>{paras(c['paras'])}{bullets(c.get('bullets'))}</div></div><aside class='side'>{table(c['table'])}{note(c.get('note'))}</aside></section>")
    flush()
    return "".join(out)


def signs(u):
    """The signs found in the answers, at the top of Medical. The first page has no verdict."""
    if not u.get("findings"):
        return ""
    rows = "".join(f"<tr><th scope='row'><span class='pill {R.PRIORITY[f['band']]}'>{R.PRIORITY[f['band']]}</span></th><td><b>{i(f['sign'])}</b></td><td>{i(f['guidance'])}</td><td>{i('; '.join(f['matched']))}</td></tr>" for f in u["findings"])
    return (f"<section class='wide signs'><h3>Signs to act on</h3><div class='lead'>{note(R.SIGNS_NOTE)}</div><div class='tw'><table class='t'><thead><tr><th scope='col' style='width:12%'>Urgency</th><th scope='col' style='width:24%'>Sign</th>"
            f"<th scope='col' style='width:40%'>What to do</th><th scope='col' style='width:24%'>From your answers</th></tr></thead><tbody>{rows}</tbody></table></div></section>")


def links(b, cls, title, extra=""):
    rows = "".join("<p>" + (f"<a href='{x['url']}' rel='noopener'>{i(x['name'])}</a>" if x.get("url") else f"{i(x['name'])} <span class='soon'>coming soon</span>") + "</p>" for x in b)
    return f"<div class='shelf {cls}'><h3>{i(title)}</h3>{extra}{rows}</div>"


def area(n, a, d, copy):
    k, s = a["key"], d["scores"]["areas"].get(a["key"])
    told, cta, rem, ln = (C.find(a["blocks"], x) for x in ("told", "cta", "reminders", "links"))
    score = f"<b>{s['score']}</b>/100 · {i(s['band'])}" if s else "Not scored"
    facts = "<dl>" + "".join(f"<div><dt>{i(x)}</dt><dd>{i(y)}</dd></div>" for x, y in told["items"]) + "</dl>" if told and told["items"] else "<p>No answers in this area yet.</p>"
    out = (f"<section class='sec {k}' id='{k}'><header class='open'><div><h2><span>{n}. </span>{R.TITLES[k]}</h2><p class='score'>{score}</p>{'<p class=stand>' + i(a['intro']) + '</p>' if a.get('intro') else ''}</div>{C.section_art(copy['animal'], k)}</header>"
           f"<div class='told'><div class='in'><h4>What you told us</h4>{facts}<p class='why'>Why: {i(a['why'])}</p></div></div>")
    if k == "medical":
        out += signs(d.get("urgency") or {})
    out += content(a["blocks"], d) + "<section class='back'><div class='in'>"
    if cta:
        out += f"<div class='ad'><h3>Something specific going on?</h3><p>{i(R.CTA.format(examples=cta['examples'], animal=copy['animal']))}</p></div>"
    if rem:
        out += f"<div class='clip'><h3>Make it easier on you</h3><p>{i(R.REMIND)}</p>{bullets(rem['items'])}</div>"
    if ln:
        out += links(ln.get("videos", []), "vid", "Spencera training videos") + links(ln.get("brands", []), "shop", "Our Trusted & Recommended Brands", "<p class='note'>We use these for our own animals too.</p>")
    return out + "</div></section></section>"


def score(d, copy):
    pet, sc, u = d["pet"], d["scores"], d.get("urgency") or {}
    name, animal = i(pet["name"]), copy["animal"]
    out = "<div class='p-score'>"
    if d.get("disclaimer"):
        text, warn = d["disclaimer"][:-1] or d["disclaimer"], d["disclaimer"][-1:] if len(d["disclaimer"]) > 1 else []
        out += f"<section class='letter'><div class='ed'><h3>Before you read this report</h3><div class='bfr'><div>{paras(text)}</div><div>{paras(warn)}</div></div></div></section>"
    have = [k for k in R.ORDER if k in sc["areas"]]
    if d.get("hide_scores"):
        out += f"<section class='wide empty'><p>{i(d['lead'])}</p></section>"
    else:
        bars = "".join(f"<div class='b {k}'><span>{R.TITLES[k]}</span><div class='tr' role='img' aria-label='{R.TITLES[k]}: {sc['areas'][k]['score']}, healthy {animal} {sc['areas'][k]['peer']}'>"
                       f"<i style='width:{sc['areas'][k]['score']}%'><em>{sc['areas'][k]['score']}</em></i><u style='left:{sc['areas'][k]['peer']}%'></u></div><b>{sc['areas'][k]['peer']}</b></div>" for k in have)
        out += (f"<section class='scores'><div class='in'><div><h3>Overall Care Score</h3><p class='n'>{sc['overall']}<small> / 100</small></p><p class='band'>{i(sc['band'])}</p>"
                f"<p class='note'>Healthy {animal} of the same age: {sc['peer_overall']} / 100 · Based on {i(sc['areas_used'])} areas</p><p class='note'>A care guide based on your answers, not a diagnosis.</p></div>"
                f"<div><h3>{name} vs. a healthy {i(pet['peer_label_short'])} of the same age</h3>{bars}<p class='note'>Colored bars: {name} · Black line and number on the right: a healthy {animal}</p></div></div></section>")
    lead = [d["lead"]] if d.get("lead") and not d.get("hide_scores") else []
    flags = "".join(f"<div class='flag'>{paras([x])}</div>" for x in lead + list(pet.get("notes") or []))
    if u.get("gaps"):
        flags += f"<div class='clip'><h3>Add these for a fuller check</h3>{bullets(u['gaps'])}</div>"
    if flags:
        out += f"<section class='wide flags'>{flags}</section>"
    if not d.get("hide_scores"):
        why = {a["key"]: a["driver"] for a in d["areas"]}
        out += (f"<section class='wide pull'><h3>What's pulling the score down</h3>" + table({"columns": ["Area", pet["name"], f"Healthy {animal}", "Share of score", "Main reason"],
                "rows": [[R.TITLES[k], sc["areas"][k]["score"], sc["areas"][k]["peer"], f"{sc['areas'][k]['weight']}%", why[k]] for k in have]}) + note(copy["score_note"]) + "</section>")
    return out + f"<section class='ask'><div class='in'><h3>{i(copy['ask_title'])}</h3><p>{i(copy['ask'])}</p></div></section></div>"


def footer(d, copy, sources=True):
    src = d.get("sources") or []
    more = (f"<details{' open' if d.get('sources_open') else ''}><summary>Sources</summary><ol>" + "".join(f"<li>{i(x)}</li>" for x in src) + "</ol></details>" if src else "") + f"<p class='copy'>{i(R.COPYRIGHT)}</p>" if sources else ""
    return f"<footer><div class='in'><p class='disc'>{i(copy['footer'])}</p>{more}<p class='copy'>Data as of {i(d['data_as_of'])}</p></div></footer>"


def emergency(d, copy):
    """Short on purpose: no score, no care plan, and never the word "aborted"."""
    pet, u = d["pet"], d["urgency"]
    return shell(u["headline"], f"<section class='em'><div class='in'><p class='lg'><img src='{C.logo()}' alt='Spencera'></p><h1>{i(u['headline'])}</h1><p class='go'>{i(u['message'])}</p><p class='q'>What you told us: {i('; '.join(u['reported']))}.</p>"
                 f"<h2>{i(u.get('tips_title', 'On the way'))}</h2>{bullets(u['on_the_way'])}<p class='st'>{i(u['resume'])}</p><p class='who'><b>{i(pet['name'])}</b> {i(pet['subtitle'])}</p></div></section>{footer(d, copy, sources=False)}")


def page(d):
    copy = R.copy(d)
    if d.get("aborted"):
        return emergency(d, copy)
    pet = d["pet"]
    made = f"<p class='made'>Illustrative sample: a made-up {copy['animal']} and made-up answers</p>" if pet.get("sample") else ""
    cover = (f"<div class='p-cover'><header class='cover'><p class='lg'><img src='{C.logo()}' alt='Spencera'></p><div class='cl'><h1{' class=long' if len(pet['name']) > 8 else ''}><span>Health Scorecard: </span>{i(pet['name'])}</h1><p class='meta'>{i(pet['subtitle'])}</p>{made}</div>{C.pet_picture(d, 'pp')}</header>"
             "<nav class='toc' aria-label='Sections'>" + "".join(f"<a href='#{a['key']}'>{n}. {R.TITLES[a['key']]}</a>" for n, a in enumerate(d["areas"], 1)) + "</nav></div>")
    return shell(f"Health Scorecard: {pet['name']}", cover + score(d, copy) + "".join(area(n, a, d, copy) for n, a in enumerate(d["areas"], 1)) + footer(d, copy))
