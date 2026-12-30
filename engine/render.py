#!/usr/bin/env python3
"""Render a Spencera Health Scorecard HTML from a content JSON.

Usage: render_scorecard.py content.json out.html
content.json = {"pet": {...}, "scores": <output of score.py>, "areas": [...], "sources": [...], "data_as_of": "..."}
Layout, colours, fixed copy (CTA, reminders intro, footer, flag legend) live here so every report looks the same.
Inline text: **bold**, [label](https://url), {{red}} (pending vet-panel review), {{blue}} (pending legal review).
"""
import html, json, re, sys

COLORS = {"medical": "#2e8b6a", "nutritional": "#d9822b", "activity": "#2f7fc1", "behavioral": "#8b5cbf", "hygiene": "#cf4f7c"}
TITLES = {"medical": "Medical", "nutritional": "Nutritional", "activity": "Activity", "behavioral": "Behavioral", "hygiene": "Hygiene"}
ORDER = ["medical", "nutritional", "activity", "behavioral", "hygiene"]
CTA = ("For questions like {examples}, start with <b>Spencera AI Care Summary &amp; Insights</b> in the Spencera app. "
       "It reviews your dog's history and answers, tells you how urgent it looks, and can connect you to a Spencera Remote Vet or a nearby clinic. "
       "It's a starting point, not a diagnosis.")
REMIND = ("Let Spencera remember for you. Open <b>Reminders</b> in the Spencera app, tap <b>+</b>, and add these with their repeat schedule. "
          "You'll get a nudge on your phone when each one is due, and you can tick it off when it's done.")
FOOTER = ("<b>A care guide based on your answers, not a diagnosis.</b> For a specific medical question, start with Spencera AI Care Summary &amp; Insights in the Spencera app, "
          "then a Spencera Remote Vet or your own veterinarian. Spencera does not prescribe medicines or doses. If anything looks urgent (trouble breathing, collapse, a swollen belly, suspected poisoning), go to an emergency vet now.")
LEGEND = " <span class='dot red'></span> = pending vet-panel review &middot; <span class='dot blue'></span> = pending legal review."

# Species wording. Dog text is the default; cat and horse reports set content["animal"].
_ANIMAL = "dog"
TOP_CTA = {
    "dog": ("<div class='cta' style='--c:var(--g);--t:#eef5f1'><h4>Have a specific health question about your dog?</h4><p>Start with <b>Spencera AI Care Summary &amp; Insights</b> in the app. Describe what you're seeing (a limp, itchy skin, a change in appetite or thirst, a reaction after a vaccine) and it summarizes your dog's history and answers, explains what may matter, and tells you how soon to act. From there you can connect with a Spencera Remote Vet, or get directions to an in-person vet. <b>It's a starting point, not a diagnosis.</b> For emergencies such as trouble breathing, collapse, a swollen belly, a seizure or suspected poisoning, go straight to an emergency vet.</p></div>"),
    "cat": ("<div class='cta' style='--c:var(--g);--t:#eef5f1'><h4>Have a specific health question about your cat?</h4><p>Start with <b>Spencera AI Care Summary &amp; Insights</b> in the app. Describe what you're seeing (vomiting or hairballs, itchy skin, a change in appetite or thirst, peeing outside the litter box) and it summarizes your cat's history and answers, explains what may matter, and tells you how soon to act. From there you can connect with a Spencera Remote Vet, or get directions to an in-person vet. <b>It's a starting point, not a diagnosis.</b> For emergencies such as trouble breathing or open-mouth breathing, collapse, straining to pee with little or nothing coming out, a seizure or suspected poisoning (including lilies), go straight to an emergency vet.</p></div>"),
    "horse": ("<div class='cta' style='--c:var(--g);--t:#eef5f1'><h4>Have a specific health question about your horse?</h4><p>Start with <b>Spencera AI Care Summary &amp; Insights</b> in the app. Describe what you're seeing (a cough, a swollen leg, dropped feed, an itchy tail) and it summarizes your horse's history and answers, explains what may matter, and tells you how soon to act. From there you can connect with a Spencera Remote Vet, or find an equine vet near you. <b>It's a starting point, not a diagnosis.</b> For emergencies such as colic, trouble breathing, choke, a deep wound, a horse that can't get up or won't put weight on a leg, call an emergency vet straight away.</p></div>"),
}
FOOTER_HORSE = ("<b>A care guide based on your answers, not a diagnosis.</b> For a specific medical question, start with Spencera AI Care Summary &amp; Insights in the Spencera app, "
                "then a Spencera Remote Vet or your own veterinarian. Spencera does not prescribe medicines or doses. If anything looks urgent (colic, trouble breathing, choke, a deep wound, a horse that can't get up or won't put weight on a leg), call an emergency vet now.")
FOOTER_CAT = ("<b>A care guide based on your answers, not a diagnosis.</b> For a specific medical question, start with Spencera AI Care Summary &amp; Insights in the Spencera app, "
              "then a Spencera Remote Vet or your own veterinarian. Spencera does not prescribe medicines or doses. If anything looks urgent (trouble breathing, collapse, straining to pee with little or nothing coming out, suspected poisoning), go to an emergency vet now.")

# Small exotics: (what the owner may be seeing, emergency signs)
_EXOTIC = {
    "rabbit": ("eating a little less, a runny nose, a messy bottom, scratching", "not eating, no droppings or fewer than usual, trouble breathing, a head tilt, maggots, collapse, or dragging the back legs"),
    "guinea pig": ("eating less, crusty eyes, hair loss, a sore foot", "not eating, no droppings or fewer than usual, trouble breathing, a bloated belly, not being able to pee, or collapse"),
    "bird": ("fluffed feathers, a change in droppings, plucking, less talking", "trouble breathing or tail bobbing, sitting on the cage floor, bleeding, or breathing in fumes from a nonstick pan"),
    "hamster": ("eating less, a new lump, sneezing, running less at night", "trouble breathing, collapse, a seizure, bleeding, or something pink sticking out of the bottom"),
    "ferret": ("hair loss on the tail, itching, less energy, drooling", "trouble breathing, collapse, a seizure, weak back legs, not being able to pee, or swallowing rubber or foam"),
    "gerbil": ("a sore nose, sneezing, a lump, less digging", "trouble breathing, collapse, a long seizure, or bleeding"),
    "rat": ("sneezing, red-brown stains around the eyes, a new lump, scratching", "trouble breathing, collapse, a seizure, or bleeding"),
    "mouse": ("sneezing, a lump, scratching, less activity at night", "trouble breathing, bluish feet or gums, collapse, a seizure, or bleeding"),
    "chinchilla": ("eating less, a wet chin, bald patches, watery eyes", "not eating, no droppings, overheating, trouble breathing, a swollen belly, or not being able to pee"),
    "fish": ("spots, clamped fins, less appetite, odd swimming", "gasping at the surface, several fish dying at once, spinning, or a chemical in the water"),
    "reptile": ("skipped meals, a runny nose, swollen eyes, weight loss", "struggling to breathe, going limp, a seizure, bleeding, or tissue sticking out of the vent"),
}
_PLURAL, _GO = {"fish": "fish", "mouse": "mice"}, {"fish": "fix the water and call a fish vet right away"}
for _k, (_see, _now) in _EXOTIC.items():
    TOP_CTA[_k] = (f"<div class='cta' style='--c:var(--g);--t:#eef5f1'><h4>Have a specific health question about your {_k}?</h4><p>Start with <b>Spencera AI Care Summary &amp; Insights</b> in the app. Describe what you're seeing ({_see}) and it summarizes your {_k}'s history and answers, explains what may matter, and tells you how soon to act. "
                   f"From there you can connect with a Spencera Remote Vet, or find a vet near you who treats {_PLURAL.get(_k, _k + 's')}. <b>It's a starting point, not a diagnosis.</b> For emergencies such as {_now}, {_GO.get(_k, 'go straight to a vet')}.</p></div>")
_FOOTERS = {k: ("<b>A care guide based on your answers, not a diagnosis.</b> For a specific medical question, start with Spencera AI Care Summary &amp; Insights in the Spencera app, "
                f"then a Spencera Remote Vet or your own veterinarian. Spencera does not prescribe medicines or doses. If anything looks urgent ({v[1]}), {_GO.get(k, 'go to a vet now')}.") for k, v in _EXOTIC.items()}


def _sp(s):
    """Swap the dog wording in shared copy for the current animal."""
    return s if _ANIMAL == "dog" else s.replace("your dog's", f"your {_ANIMAL}'s").replace("ideal-weight dog", f"ideal-weight {_ANIMAL}")


def footer():
    return dict(_FOOTERS, dog=FOOTER, horse=FOOTER_HORSE).get(_ANIMAL, FOOTER_CAT)


CSS = """
:root{--g:#2e8b6a;--ink:#1d2b26;--muted:#5b6b65;--line:#cfe3da;--bg:#f4f5f4}
*{box-sizing:border-box}body{margin:0;background:#fff;color:var(--ink);font:15px/1.5 Inter,system-ui,Segoe UI,Arial,sans-serif}
.page{max-width:1000px;margin:0 auto;padding:24px}
h1,h2{font-family:Georgia,'Times New Roman',serif;font-weight:500;margin:0}
.hdr{border:2px solid #8fbfae;border-radius:18px;padding:22px 26px;background:linear-gradient(90deg,#fbeee6 0,#fbeee6 35%,#e1ece6 35%);position:relative}
.hdr h1{color:var(--g);font-size:34px}.hdr .brand{position:absolute;right:26px;top:20px;font-weight:700;font-size:26px}
.pill{display:inline-block;border:1px solid #f0c3a8;background:#fbe3d3;border-radius:999px;padding:3px 14px;font-size:13px;margin-top:8px}
.lead{border-left:6px solid var(--g);background:#eef5f1;border-radius:6px;padding:14px 20px;margin:18px 0}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin:18px 0}.grid.one{grid-template-columns:1fr}
.card{background:#fff;border:1px solid var(--line);border-top:5px solid var(--c,var(--g));border-radius:14px;padding:18px 22px}
.card h3{margin:0 0 10px;font-size:16px;font-weight:500;color:var(--c,var(--g))}.card h3:before{content:"";display:inline-block;width:10px;height:10px;border-radius:50%;background:var(--c,var(--g));margin-right:8px}
.card p{margin:0 0 10px}.note{font-size:12.5px;color:var(--muted)}
.big{font-family:Georgia,serif;font-size:84px;line-height:1;color:var(--g)}.big small{font-family:inherit;font-size:20px;color:var(--muted)}
.badge{display:inline-block;border:2px solid var(--c,var(--g));border-radius:999px;padding:6px 16px;font-weight:500;background:#fff}
.bars{display:grid;gap:14px}.bar{display:grid;grid-template-columns:110px 1fr 36px;align-items:center;gap:10px}
.track{position:relative;height:26px;background:linear-gradient(90deg,transparent 0,transparent 19.6%,#eee 19.6%,#eee 20%,transparent 20%) }
.fill{height:26px;border-radius:5px}.peer{position:absolute;top:-4px;width:3px;height:34px;background:#888}
table{width:100%;border-collapse:collapse;font-size:14px}th{background:var(--th,#e3efe9);text-align:left;font-size:12px;letter-spacing:.05em;text-transform:uppercase;padding:10px 12px}
td{padding:9px 12px;border-top:1px solid #e6ece9;vertical-align:top}tr:nth-child(even) td{background:#fafbfa}
.tw{border:1px solid var(--line);border-radius:10px;overflow:hidden;margin:6px 0 10px}
.area{margin-top:34px;border-left:6px solid var(--c);background:linear-gradient(90deg,var(--t),#fff);border-radius:6px;padding:14px 20px;display:flex;justify-content:space-between;align-items:center}
.area h2{font-size:28px;color:var(--c)}.why{border-left:6px solid var(--c);background:var(--t);border-radius:6px;padding:10px 16px;margin:12px 0;font-weight:500}
.cta{border-left:6px solid var(--c);background:var(--t);border-radius:6px;padding:14px 20px;margin:18px 0}.cta h4{margin:0 0 6px;color:var(--c);font-weight:500}
.rem{border:2px dashed var(--c);background:var(--t);border-radius:12px;padding:16px 20px;margin:18px 0}.rem h4{margin:0 0 6px;color:var(--c);font-weight:500}.rem ul{margin:8px 0 0 20px;padding:0}
.soon{font-size:12px;background:#fbe9dc;border:1px solid #efd0bb;border-radius:999px;padding:1px 10px;margin-left:6px;white-space:nowrap}
.dot{display:inline-block;width:12px;height:12px;border-radius:50%;vertical-align:-1px;margin:0 2px}.dot.red{background:#e03a3a}.dot.blue{background:#3a78e0}
.bandpill{display:inline-block;border:1px solid;border-radius:999px;padding:2px 10px;font-size:12.5px;font-weight:500;white-space:nowrap}
.abort h4{font-size:22px}.abort{border-left-width:10px}
.foot{border-top:6px solid var(--g);margin-top:36px;padding-top:14px;font-size:13px}details{margin:10px 0}
.disc{border:1px solid #e6d3c4;background:#fdf8f4;border-radius:12px;padding:14px 20px;margin:18px 0;font-size:14px}.disc h4{margin:0 0 6px}.disc p{margin:0 0 8px}
.read{font-size:13px;color:var(--muted);margin-top:6px}.intro{margin:14px 2px;color:#33433d}
.told{border:1px solid #dfe5e2;background:#f7f9f8;border-radius:10px;padding:12px 18px;margin:12px 0}.told h4{margin:0 0 6px;font-size:13px;letter-spacing:.05em;text-transform:uppercase;color:var(--muted)}
.told dl{display:grid;grid-template-columns:max-content 1fr;gap:3px 16px;margin:0;font-size:14px}.told dt{color:var(--muted)}.told dd{margin:0}
.feat h4{margin:16px 0 6px;color:var(--c,var(--g));font-weight:500}
@media(max-width:760px){.grid{grid-template-columns:1fr}.bar{grid-template-columns:90px 1fr 30px}}
@media print{@page{size:A4;margin:12mm}body{font-size:10.5px}.page{max-width:none;padding:0}.grid{grid-template-columns:1fr 1fr;gap:10px;margin:10px 0}.grid.one{grid-template-columns:1fr}
.card{padding:10px 14px;border-radius:10px}.card,.tw,.told,.cta,.rem,.why{break-inside:avoid}table{font-size:10px}th{font-size:9px;padding:6px 8px}td{padding:5px 8px}
.big{font-size:60px}.area{break-after:avoid;margin-top:18px}.area h2{font-size:22px}.hdr h1{font-size:26px}details{display:block}details>summary{list-style:none}}
"""


FOLD_CSS = """.sec>summary{list-style:none;cursor:pointer}.sec>summary::-webkit-details-marker{display:none}
.sec>summary .badge:after{content:" \\25BE  Show"}.sec[open]>summary .badge:after{content:" \\25B4  Hide"}.sec>summary:focus-visible{outline:3px solid var(--c);outline-offset:3px}
@media print{.sec>summary .badge:after,.sec[open]>summary .badge:after{content:""}}"""
FOLD_JS = "<script>addEventListener('beforeprint',function(){document.querySelectorAll('details.sec').forEach(function(x){x.open=true})})</script>"
SHOW_REVIEW_DOTS = False   # Abhishek, 20 Dec 2026: remove the red and blue dots and their legend for now


def inline(s):
    s = html.escape(str(s), quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)([^*]+?)\*(?![\w*])", r"<i>\1</i>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" rel="noopener">\1</a>', s)
    s = s.replace("&amp;middot;", "&middot;")
    if not SHOW_REVIEW_DOTS:
        return re.sub(r"\s*\{\{(red|blue)\}\}", "", s)
    return s.replace("{{red}}", "<span class='dot red'></span>").replace("{{blue}}", "<span class='dot blue'></span>")


def tint(c):
    return {"#2e8b6a": "#eef5f1", "#d9822b": "#fbf1e7", "#2f7fc1": "#eaf2fa", "#8b5cbf": "#f1ecf8", "#cf4f7c": "#fcecf1", "#4a6f8a": "#edf2f6"}[c]


# U1-U5 are internal. Owners only ever see High, Medium or Low (Neeraj, 30 Dec 2026)
PRIORITY = {"U1": "High", "U2": "High", "U3": "Medium", "U4": "Low", "U5": "Low"}
PRIORITY_COLORS = {"High": ("#c62828", "#fdecea"), "Medium": ("#a66a00", "#fdf3e0"), "Low": ("#2e8b6a", "#eef5f1")}


def priority_pill(band):
    p = PRIORITY[band]
    c, t = PRIORITY_COLORS[p]
    return f"<span class='bandpill' style='border-color:{c};color:{c};background:{t}'>{p}</span>"


def gaps_block(u):
    if not u.get("gaps"):
        return ""
    return "<div class='rem' style='--c:#5b6b65;--t:#f6f7f6'><h4>Add these for a fuller check</h4><ul>" + "".join(f"<li>{inline(g)}</li>" for g in u["gaps"]) + "</ul></div>"


def signs_block(u):
    """The signs found in the answers. Shown inside the Medical section; the first page has no verdict."""
    if not u.get("findings"):
        return ""
    rows = [[priority_pill(f["band"]), inline(f["sign"]), inline(f["guidance"]), inline("; ".join(f["matched"]))] for f in u["findings"]]
    return ("<div class='grid one'><div class='card'><h3>Signs to act on</h3>"
            "<p class='note'>High: act today. Medium: book a vet visit or fix it soon. Low: a tip, or something for the next checkup.</p>"
            "<div class='tw'><table><tr><th>Urgency</th><th>Sign</th><th>What to do</th><th>From your answers</th></tr>" +
            "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in rows) + "</table></div></div></div>")


def render_aborted(d):
    """Owner-facing emergency page. Short on purpose: no score, no care plan, never the word "aborted"."""
    pet, u = d["pet"], d["urgency"]
    tips = "".join(f"<li>{inline(t)}</li>" for t in u["on_the_way"])
    body = (f"<div class='cta abort' style='--c:#c62828;--t:#fdecea;margin-top:0'><h4>{inline(u['headline'])}</h4>"
            f"<p><b>{inline(u['message'])}</b></p>"
            f"<p>What you told us: {inline('; '.join(u['reported']))}.</p>"
            f"<p><b>{inline(u.get('tips_title', 'On the way'))}</b></p><ul>{tips}</ul>"
            f"<p>{inline(u['resume'])}</p>"
            + ("<p class='note'>Wording pending vet and legal review <span class='dot red'></span></p>" if SHOW_REVIEW_DOTS else "") + "</div>"
            f"<div class='hdr'><div class='brand'>spencera</div><h1>{inline(pet['name'])}</h1><p>{inline(pet['subtitle'])}</p></div>"
            f"<div class='foot'><p>{footer()}</p><p class='note' style='text-align:center'>Data as of {inline(d['data_as_of'])}</p></div>")
    return f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{html.escape(u['headline'])}</title><style>{CSS}</style></head><body><div class='page'>{body}</div></body></html>"


def card(c):
    body = "".join(f"<p>{inline(p)}</p>" for p in c.get("paras", []))
    if c.get("bullets"):
        body += "<ul>" + "".join(f"<li>{inline(b)}</li>" for b in c["bullets"]) + "</ul>"
    if c.get("table"):
        body += table(c["table"], bare=True)
    if c.get("note"):
        body += f"<p class='note'>{inline(c['note'])}</p>"
    return f"<div class='card'><h3>{inline(c['title'])}</h3>{body}</div>"


def told(b):
    rows = "".join(f"<dt>{inline(k)}</dt><dd>{inline(v)}</dd>" for k, v in b["items"])
    return f"<div class='told'><h4>What you told us</h4><dl>{rows}</dl></div>" if rows else "<div class='told'><h4>What you told us</h4><p class='note'>No answers in this area yet.</p></div>"


def table(t, bare=False):
    head = "".join(f"<th>{inline(h)}</th>" for h in t["columns"])
    rows = "".join("<tr>" + "".join(f"<td>{inline(x)}</td>" for x in r) + "</tr>" for r in t["rows"])
    out = f"<div class='tw'><table><tr>{head}</tr>{rows}</table></div>"
    if bare:
        return out
    title = f"<h3>{inline(t['title'])}</h3>" if t.get("title") else ""
    intro = f"<p class='note'>{inline(t['intro'])}</p>" if t.get("intro") else ""
    after = "".join(f"<p>{inline(x)}</p>" for x in t.get("after", []))
    note = f"<p class='note'>{inline(t['note'])}</p>" if t.get("note") else ""
    return f"<div class='card'>{title}{intro}{out}{after}{note}</div>"


def block(b, c, area_cta):
    t = b["type"]
    if t == "cards":
        cols = "grid" if len(b["cards"]) > 1 else "grid one"
        return f"<div class='{cols}'>" + "".join(card(x) for x in b["cards"]) + "</div>"
    if t == "table":
        return "<div class='grid one'>" + table(b) + "</div>"
    if t == "told":
        return told(b)
    if t == "feature":
        body = "".join(f"<p>{inline(x)}</p>" for x in b["paras"])
        for tb in b["tables"]:
            body += (f"<h4>{inline(tb['title'])}</h4>" if tb.get("title") else "") + table(tb, bare=True) + (f"<p class='note'>{inline(tb['note'])}</p>" if tb.get("note") else "")
        body += "".join(f"<p>{inline(x)}</p>" for x in b["after"])
        return f"<div class='grid one'><div class='card feat'><h3>{inline(b['title'])}</h3>{body}</div></div>"
    if t == "cta":
        return f"<div class='cta'><h4>Something specific going on?</h4><p>{_sp(CTA.format(examples=inline(b['examples'])))}</p></div>"
    if t == "reminders":
        return f"<div class='rem'><h4>Make it easier on you</h4><p>{REMIND}</p><ul>" + "".join(f"<li>{inline(i)}</li>" for i in b["items"]) + "</ul></div>"
    if t == "links":
        def lst(items):
            return "".join(f"<p>{('<a href=%s>%s</a>' % (chr(34)+i['url']+chr(34), inline(i['name']))) if i.get('url') else inline(i['name']) + '<span class=soon>coming soon</span>'}</p>" for i in items)
        return ("<div class='grid'><div class='card'><h3>Spencera training videos</h3>" + lst(b.get("videos", [])) +
                "</div><div class='card'><h3>Our Trusted &amp; Recommended Brands</h3><p class='note'>We use these for our own animals too.</p>" + lst(b.get("brands", [])) + "</div></div>")
    raise ValueError(f"unknown block type {t}")


def reading_time(body):
    """Reading-time line (review meeting 19 Dec 2026). Full read at 180-250 words a minute, rounded to 5 minutes."""
    words = len(re.sub(r"<[^>]+>", " ", body).split())
    lo, hi = max(5, round(words / 250 / 5) * 5), max(10, round(words / 180 / 5) * 5)
    return f"Full report: about {lo}-{hi} minutes to read. The summary on this first screen takes about 2 minutes."


def render(d):
    global _ANIMAL
    _ANIMAL = d.get("animal", "dog")
    if d.get("aborted"):
        return render_aborted(d)
    pet, sc = d["pet"], d["scores"]
    p = []
    if d.get("disclaimer"):
        p.append("<div class='disc'><h4>Before you read this report</h4>" + "".join(f"<p>{inline(x)}</p>" for x in d["disclaimer"]) + "</div>")
    if d.get("urgency"):
        p.append(gaps_block(d["urgency"]))
    big = TITLES[sc["biggest_gap_area"]].lower()
    score_start = len(p)
    if d.get("lead"):   # an animal can bring its own summary sentence
        p.append(f"<div class='lead'>{inline(d['lead'])}</div>")
    else:
        p.append(f"<div class='lead'>{inline(pet['name'])} scores <b>{sc['overall']}</b> out of 100, <b>{sc['gap']}</b> points below a healthy {inline(pet['peer_label'])} ({sc['peer_overall']}). {pet['pronoun_poss'].capitalize()} biggest gap is <b>{big}</b>.</div>")
    for n_ in pet.get("notes", []):
        p.append(f"<div class='lead' style='border-color:#d9822b;background:#fbf1e7'>{inline(n_)}</div>")
    bars = "".join(
        f"<div class='bar'><span>{TITLES[k]}</span><div class='track'><div class='fill' style='width:{sc['areas'][k]['score']}%;background:{COLORS[k]}'></div><div class='peer' style='left:{sc['areas'][k]['peer']}%'></div></div><b>{sc['areas'][k]['peer']}</b></div>"
        for k in ORDER if k in sc["areas"])
    p.append("<div class='grid'><div class='card'><h3>Overall Care Score</h3><div class='big'>%d<small> / 100</small></div><p><span class='badge'>%s</span></p>"
             "<p class='note'>Healthy-peer reference: %d / 100 &middot; Based on %s areas<br>A care guide based on your answers, not a diagnosis.</p></div>" % (sc["overall"], sc["band"], sc["peer_overall"], sc["areas_used"]) +
             f"<div class='card'><h3>{inline(pet['name'])} vs. a healthy {inline(pet['peer_label_short'])} of the same age</h3><div class='bars'>{bars}</div><p class='note'>Bars: {inline(pet['name'])} (colored by area) &middot; grey number: healthy-peer reference</p></div></div>")
    rows = [[TITLES[k], sc["areas"][k]["score"], sc["areas"][k]["peer"], sc["areas"][k]["weight"], next(a["driver"] for a in d["areas"] if a["key"] == k)] for k in ORDER if k in sc["areas"]]
    p.append("<div class='grid one'>" + table({"title": "What's pulling the score down", "columns": ["Area", pet["name"], "Healthy peer", "Weight %", "Main driver"], "rows": rows,
             "note": _sp("*Bands: 85-100 Doing well &middot; 70-84 Good, a few to-dos &middot; 50-69 Needs attention &middot; under 50 Talk to your vet. The overall score is the weighted average of the areas. \"Healthy peer\" is an illustrative benchmark (what an ideal-weight dog of the same breed and age with full preventive care would score on these questions), not population data.* {{red}} *Score method and weights pending vet-panel approval.*")}) + "</div>")
    if d.get("hide_scores"):   # nothing could be scored: say so instead of showing an empty score card
        p[score_start:] = p[score_start:score_start + 1 + len(pet.get("notes", []))]
    p.append(TOP_CTA[_ANIMAL])
    for n, a in enumerate(d["areas"], 1):
        k = a["key"]
        c = COLORS[k]
        s = sc["areas"].get(k)
        badge = f"<b style='color:{c}'>{s['score']}</b>/100 &middot; {s['band']}" if s else "Not scored"
        fold = d.get("collapsible")   # sections start closed on screen; a sample report and any printout stay open
        head = f"<div class='area'><h2>{n}. {TITLES[k]}</h2><span class='badge'>{badge}</span></div>"
        signs = signs_block(d.get("urgency") or {}) if k == "medical" else ""
        show = pet.get("sample") or (signs and any(PRIORITY[f["band"]] != "Low" for f in d["urgency"]["findings"]))   # never fold away a High or Medium sign
        p.append((f"<details class='sec'{' open' if show else ''} style='--c:{c};--t:{tint(c)};--th:{tint(c)}'><summary>{head}</summary>" if fold
                  else f"<div style='--c:{c};--t:{tint(c)};--th:{tint(c)}'>{head}"))
        if a.get("intro"):
            p.append(f"<p class='intro'>{inline(a['intro'])}</p>")
        blocks = a["blocks"]
        # "What you told us" first, then "Why", then our recommendations
        if blocks and blocks[0]["type"] == "told":
            p.append(told(blocks[0]))
            blocks = blocks[1:]
        p.append(f"<div class='why'>Why: {inline(a['why'])}</div>")
        p.append(signs)
        p.extend(block(b, c, None) for b in blocks)
        p.append("</details>" if fold else "</div>")
    src = "".join(f"<li>{inline(s)}</li>" for s in d.get("sources", []))
    p.append(f"<div class='foot'><p>{footer()}{LEGEND if SHOW_REVIEW_DOTS else ''}</p><details{' open' if d.get('sources_open') else ''}><summary>Sources</summary><ol>{src}</ol></details><p class='note'>&copy; 2026 Spencera Inc. All rights reserved. Proprietary and Confidential. Not to be distributed without prior written consent of Spencera Inc.</p><p class='note' style='text-align:center'>Data as of {inline(d['data_as_of'])}</p></div>")
    body = "".join(p)
    sample = f"<div class='pill'>Illustrative sample: a made-up {_ANIMAL} and made-up answers</div>" if pet.get("sample") else ""
    hdr = (f"<div class='hdr'><div class='brand'>spencera</div><h1>Health Scorecard: {inline(pet['name'])}</h1><p>{inline(pet['subtitle'])}</p>"
           f"<div class='read'>{reading_time(body)}</div>{sample}</div>")
    extra = FOLD_CSS if d.get("collapsible") else ""
    script = FOLD_JS if d.get("collapsible") else ""
    return f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Health Scorecard: {html.escape(pet['name'])}</title><style>{CSS}{extra}</style></head><body><div class='page'>{hdr}{body}</div>{script}</body></html>"


if __name__ == "__main__":
    data = json.load(open(sys.argv[1]))
    open(sys.argv[2], "w", encoding="utf-8").write(render(data))
    print("wrote", sys.argv[2])
