"""Horse recommendation rules. Same structure as engine/cat/rules.py, with its own list, ids and sources.

Rule ids: HM = medical, HN = nutritional, HA = activity, HB = behavioral, HH = hygiene, so they can't be confused with dog or cat rules.
Sources are horse Reference Library ids (E01 onwards). E37 marks a Spencera proposal with no outside source.
Every rule is DRAFT until an equine veterinarian validates its condition, wording and source. R marks text that needs that review.
"""
from . import mapping, urgency

RULES = []
R = " {{red}}"


def rule(id, area, title, when, sources):
    def wrap(fn):
        RULES.append(dict(id=id, area=area, title=title, when=when, sources=sources, fn=fn))
        return fn
    return wrap


def _j(items):
    items = [x for x in items if x]
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1] if items else ""


def _cap(s):
    return s[:1].upper() + s[1:]


def _late(c):
    return [n for k, n in mapping.CORE if c.a.get(k) in ("Overdue", "Not sure")]


# ------------------------------ MEDICAL ------------------------------
@rule("HM01", "medical", "Core vaccines", "Always", ["E01", "E38"])
def hm01(c):
    out = ["Every horse needs four **core vaccines**, whatever the lifestyle: **tetanus, EEE/WEE** (Eastern and Western encephalomyelitis), **West Nile** and **rabies**."]
    if c.months < 12:
        out.append(f"Foals need a **first series**, usually starting at 4-6 months, then a yearly booster. The dates depend on whether the dam was vaccinated before the birth (see the table below). Your vet confirms {c.name}'s dates.{R}")
    else:
        out.append(f"Adults get a booster **every year**, usually in spring before mosquitoes arrive.{R}")
    late = _late(c)
    if late:
        out.append(f"**{_cap(_j(late))}** {'is' if len(late) == 1 else 'are'} overdue or not confirmed for {c.name}. Check {c.his} records and book a visit.")
    elif c.r.get("core_vaccines_current"):
        out.append(f"{c.name}'s core vaccines are up to date.")
    return out


@rule("HM02", "medical", "Risk-based vaccines", "Always (wording depends on travel, boarding and company)", ["E01"])
def hm02(c):
    social = c.life("Shows or travels", "Boarded with other horses")
    out = [f"{c.name} {'mixes with other horses away from home or at a boarding barn' if social else 'mostly stays at home'}, so {'ask your vet about' if social else 'fewer extra vaccines may be needed. Ask again before a show, a move or a new arrival:'} "
           "**influenza**, **EHV** (rhino) and **strangles**."]
    out.append("Potomac horse fever and some others depend on your region. Your vet knows which ones are seen locally." + R)
    return out


@rule("HM03", "medical", "Deworming and egg counts", "12 months or older", ["E02", "E18"])
def hm03(c):
    if c.months < 12:
        return None
    d, res = c.a.get("deworming"), c.a.get("fec_result")
    out = ["Give every adult horse a **baseline dewormer once or twice a year**, and use a **fecal egg count** (a manure test) to find the horses that need more.",
           "The old habits of deworming every 2 months or rotating products are no longer advised, because worms become resistant."]
    if d in ("Every 2 months", "Rotating products"):
        out.append(f"{c.name} is dewormed {'every 2 months' if d == 'Every 2 months' else 'by rotating products'}. Ask your vet to move {c.him} to a plan based on egg counts.{R}")
    if d == "Not in the last year":
        out.append(f"{c.name} hasn't been dewormed in the last year. Ask your vet which product to use and when, including tapeworm cover.{R}")
    if c.r.get("no_fec"):
        out.append(f"{c.name} has no egg count from the last 12 months. Take a fresh manure sample to your vet before the next dose.")
    elif res == "High":
        out.append(f"{c.name}'s last egg count was high, so {c.he} may need one or two extra treatments a year and a repeat test to check the product worked.{R}")
    elif res in ("Low", "Medium"):
        out.append(f"{c.name}'s last egg count was {res.lower()}. Keep testing once or twice a year.")
    out.append("Pick up manure from paddocks at least twice a week. It cuts the number of worms on the grass.")
    return out


@rule("HM04", "medical", "Deworming a young horse", "Under 12 months", ["E18", "E42"])
def hm04(c):
    if c.months >= 12:
        return None
    return ["Young horses are treated differently from adults: roundworms can make them very ill, so egg counts alone are not enough.",
            f"Plan **at least four treatments in the first year**, **every 60 days from 2 months of age**: at about 2, 4 and 6 months. Your vet sets the later timing, the product and the dose by weight.{R}"]


@rule("HM05", "medical", "Coggins test (EIA)", "Always", ["E16", "E35"])
def hm05(c):
    out = ["The **Coggins test** is a blood test for equine infectious anemia (EIA), a virus with no vaccine and no treatment. Infected horses carry it for life. Test **once a year**.",
           "You need a negative test to cross state lines. How recent it must be (6 or 12 months) depends on the state, and most states also want a health certificate."]
    if c.a.get("coggins") in ("Over 12 months ago", "Never / not sure"):
        out.append(f"{c.name}'s test is out of date or not known. Ask your vet to draw blood at the next visit" + (", before the next trip or event." if c.r.get("coggins_due") else "."))
    out.append("Never share needles or syringes between horses. That is now the most common way EIA spreads in the US.")
    return out


@rule("HM06", "medical", "Laminitis watch", "Always (extra lines for horses at risk)", ["E11", "E17"])
def hm06(c):
    out = ["**Laminitis** (founder) is painful damage inside the hoof. Early signs: sore on turns, shifting weight, hot feet, a strong pulse above the hoof, or standing with the front feet stretched forward. **Call a vet straight away.**"]
    if "Laminitis (ever)" in c.conds:
        out.append(f"{c.name} has had laminitis, so another bout is more likely. " + ("Keep following your plan with your vet and farrier." if c.a.get("laminitis_plan") == "Yes" else "Ask your vet and farrier for a written plan: feeding, grass, trimming and blood tests.") + R)
    if mapping.insulin_risk(c.a):
        out.append(f"{c.name} is at raised risk. Grass sugar and weight gain are the two things you can control (see Nutritional).")
    return out


@rule("HM07", "medical", "EMS and insulin", "EMS on file, thick crest, overweight, or an easy-keeper breed or pony", ["E17", "E06"])
def hm07(c):
    known = "EMS or insulin problems" in c.conds
    if not (known or c.r.get("thick_crest") or c.heavy or c.p.get("easy_keeper") == "yes") or c.months < 24:
        return None
    out = ["**Equine metabolic syndrome (EMS)** means the body handles sugar and insulin badly. Its main danger is laminitis."]
    if known:
        out.append(f"{c.name} has EMS or insulin problems on file, so diet, weight and movement are treatment, not extras. Keep to your vet's plan and retest as advised.")
    else:
        why = _j([f"{c.his} thick crest" if c.r.get("thick_crest") else "", f"{c.his} weight" if c.heavy else "", f"{c.his} type (an easy keeper)" if c.p.get("easy_keeper") == "yes" else ""])
        out.append(f"Because of {why}, " + (f"keep up {c.his} insulin tests." if c.a.get("insulin_test") == "Within 12 months" else "ask your vet about an **insulin blood test**.") + R)
    if c.r.get("thick_crest") and c.kind == "pony":
        out.append("In ponies, a thick crest is linked with a much higher risk of high insulin.")
    return out


@rule("HM08", "medical", "PPID (Cushing's)", "15 years or older, PPID on file, or a long or slow-shedding coat", ["E10"])
def hm08(c):
    known = "PPID (Cushing's)" in c.conds
    if not (c.months >= 180 or known or mapping.ppid_signs(c.a)):
        return None
    out = ["**PPID** (Cushing's disease) is a hormone problem found in about 1 in 4 or 5 horses aged 15 or older. The clearest sign is a long coat or one that sheds late or patchily."]
    if known:
        out.append(f"{c.name} has PPID on file. Medicine improves the signs in most horses. Keep giving it as prescribed and have blood tests when your vet asks.")
        out.append(f"PPID together with high insulin raises laminitis risk, so ask for an insulin test as well.{R}")
    elif mapping.ppid_signs(c.a):
        out.append(f"You noticed a long or slow-shedding coat. Ask your vet for an **ACTH blood test**.{R}")
    else:
        out.append(f"Watch {c.name}'s coat each spring and tell your vet about slow shedding, muscle loss or drinking more.{R}")
    return out


@rule("HM09", "medical", "Colic: lower the risk", "Always", ["E28", "E29", "E04", "E40"])
def hm09(c):
    out = ["**Colic** means belly pain. Signs: looking at or biting the side, pawing, lying down and rolling, no manure, or not eating. Call your vet if signs last 15 minutes, are strong, or your horse keeps rolling.",
           "**Lower the risk:** clean water all day (warm it in winter), mostly forage, small grain meals, slow feed changes, daily turnout, and no hay on sandy ground.",
           "**Know what's normal:** most adult horses pass about 8-12 piles of manure a day."]
    past = "Colic (last 12 months)" in c.conds or "Colic surgery" in mapping.listed(c.a, "surgeries")
    if past:
        out.append(f"{c.name} has had colic before, so {c.he} needs a closer watch. Tell everyone who cares for {c.him}, and agree an emergency plan with your vet, including whether surgery is an option.{R}")
    return out


@rule("HM10", "medical", "Stomach ulcers", "Ulcers on file, hard work, large grain meals, cribbing, or eating less", ["E19"])
def hm10(c):
    known = "Stomach ulcers" in c.conds
    if not (known or c.a.get("work_level") in ("Heavy work", "Very heavy work") or c.r.get("grain_meal_pct", 0) > 0.5 or "Cribbing or wind-sucking" in c.beh or c.a.get("appetite") == "Eating less"):
        return None
    out = [("Ulcers are on file for " + c.name + ". " if known else "") + "Stomach ulcers are common in horses that work hard, eat a lot of grain, or go for hours without forage. Signs are vague: poor appetite, mild colic, weight loss or a sour mood.",
           "Only a scope of the stomach can confirm them. Your vet can treat them; antacids from the store have not been shown to work.",
           f"**What helps:** hay in front of {c.him} most of the day, less grain, some alfalfa hay if your vet agrees, and more turnout.{R}"]
    return out


@rule("HM11", "medical", "Lameness and arthritis", "Arthritis or lameness on file, stiffness today, or a senior", ["E37", "E04"])
def hm11(c):
    known = "Arthritis or lameness" in c.conds
    if not (known or "Stiff or slightly lame" in c.sel or c.senior):
        return None
    out = [("Arthritis or lameness is on file. " if known else "") + f"Steady, gentle movement and a healthy weight are the best everyday help for stiff joints. Turnout beats standing in a stall, unless your vet has ordered rest.{R}",
           "Never give bute or Banamine (flunixin) without your vet's advice, and never give two pain medicines of this kind together."]
    return out


@rule("HM12", "medical", "Breathing", "Asthma or heaves on file, or a cough today", ["E20"])
def hm12(c):
    known = "Asthma or heaves" in c.conds
    if not (known or "Cough or runny nose" in c.sel):
        return None
    out = [("Asthma is on file for " + c.name + ". " if known else f"You mentioned a cough. ") + "Equine asthma is a reaction to dust and mold, mostly from hay, straw and bedding. Cutting dust matters more than any medicine.",
           "**For barn-type asthma:** as much turnout as possible, soaked hay, low-dust bedding instead of straw, no round bales, and no sweeping while horses are inside.",
           "**For summer pasture asthma** (seen mostly in the Southeast) the advice is the opposite: keep off grass in the warm months. Ask your vet which type it is."]
    return out


@rule("HM13", "medical", "Breed watch list and gene tests", "Always (from the breed table; draft)", ["E21", "E22", "E17", "E23"])
def hm13(c):
    pre, tests = c.p["key_predispositions"], c.p["gene_tests"]
    if c.mixed:
        return [f"There is no single risk list for a mixed-breed {c.kind}. If you know one side of the family, tell your vet: some inherited conditions have a gene test.{R}"]
    if pre.startswith("No breed-specific"):
        return [f"Our sources don't list a breed-specific risk for {c.breed_plural} yet. That isn't proof there is none, so ask your vet or the breed registry.{R}"]
    return [f"Seen more often in {c.breed_plural}, or carried by some of them: {pre[:1].lower() + pre[1:] if not pre[1].isupper() else pre}.", f"Gene tests: {tests}. Most matter before breeding; some also explain muscle or skin problems.{R}"]


@rule("HM14", "medical", "Wellness exams", "Last wellness exam over 12 months ago (6 months from age 15)", ["E37", "E40"])
def hm14(c):
    m = c.r.get("months_since_wellness_exam")
    if m is None or m <= c.r.get("exam_every", 12):
        return None
    return [f"{c.name}'s last exam was more than {'6 months' if m <= 12 else 'a year'} ago, so book one now. " + (f"From age 15, {c.he} needs one every 6 months." if c.senior else "A yearly visit can cover the exam, vaccines, teeth, a Coggins test and an egg count together.") + R]


@rule("HM15", "medical", "Conditions and medicines on file", "Any condition, surgery, allergy, medicine or supplement entered", ["E37"])
def hm15(c):
    a = c.a
    out = []
    if c.conds:
        out.append(f"Conditions on file: {', '.join(c.conds)}. **Your vet's treatment plan comes first**; the advice here is general.")
    past, al = mapping.listed(a, "surgeries"), mapping.listed(a, "allergies")
    if past:
        out.append(f"Past injuries or surgeries: {', '.join(past)}.")
    if al:
        out.append(f"Allergies on file: {', '.join(al)}. Mention them at every visit." + (" Ask your vet to confirm the ones you only suspect." if a.get("allergy_confirmed") in ("Some of them", "No, only suspected") else ""))
    more = (a.get("medications") or []) + (a.get("supplements") or [])
    if more:
        out.append(f"Medicines and supplements on file: {', '.join(more)}. Spencera does not change medicines or doses. If you compete, check your sport's rules on them.")
    return out or None


@rule("HM16", "medical", "Gelding: when, and why", "Stallion or colt", ["E26"])
def hm16(c):
    if not c.stallion:
        return None
    out = ["Most male horses that won't be used for breeding are gelded (castrated). It lowers the risks of handling and prevents surprise pregnancies.",
           f"**When:** usually between 6 months and 2 years, and many vets aim for 1 to 1.5 years. Both testicles must be found and removed.{R}",
           "**Before and after:** tetanus cover must be up to date. Your vet will ask for steady exercise from the day after surgery to limit swelling. Keep him away from mares for up to two months, because he can stay fertile for weeks."]
    if c.months < 6:
        out.append(f"**For {c.name}:** at {c.age_text} there is no hurry. Ask your vet to check him and pick a date.")
    elif c.months <= 24:
        out.append(f"**For {c.name}:** at {c.age_text} he is at the usual age. If you don't plan to breed him, ask your vet about dates now.")
    else:
        out.append(f"**For {c.name}:** at {c.age_text} he can still be gelded, but surgery risk rises with age and learned habits may stay. Talk it through with your vet.{R}")
    return out


@rule("HM17", "medical", "Mare care", "Mare in foal, nursing or in season", ["E13", "E12", "E01", "E39", "E40", "E42", "E43"])
def hm17(c):
    if not c.repro:
        return None
    if c.repro == "season":
        return [f"{c.name} is in season. Mares cycle mainly from spring to fall, and mild changes in mood are normal. See your vet if she is in pain, or if the behavior is extreme or never stops.{R}"]
    out = []
    if c.infoal:
        n = c.a.get("months_in_foal")
        out += [f"Mares carry a foal for about **340 days** (roughly 11 months; 315-365 is normal). " + (f"{c.name} is about {n:g} months along." if n not in (None, "") else f"If you're not sure {c.name} is in foal, ask your vet for a scan."),
                f"**Vaccines:** EHV at 5, 7 and 9 months in foal, and the core boosters 4-6 weeks before the due date, so the foal gets protection from the first milk.{R}",
                "**Dewormers and medicines:** ask your vet before giving anything. Dewormer is avoided in the first 60 days.",
                "**Near the due date:** the udder fills over the last weeks and wax may show on the teats a day or so before. Have your vet's emergency number at the stall.",
                "**Time limits:** call your vet now if the water has broken and you can't see front feet within 10 minutes. After the birth: standing by 1 hour, nursing by 2, first manure and afterbirth by 3. If any is missed, call the vet at once.",
                urgency.RED_BAG]
    if c.nursing:
        out += ["Have the vet check mare and foal within the first day, with a blood test to see that the foal got enough first milk.", f"Watch {c.name} for fever, a hot or hard udder, poor appetite or colic, and call your vet the same day.{R}"]
    return out


@rule("HM18", "medical", "First aid at the barn", "Always", ["E04", "E09"])
def hm18(c):
    return [f"Practice taking {c.name}'s temperature, pulse and breathing rate on a normal day, so you can spot a change.",
            "Never give bute or Banamine (flunixin) before you've spoken to a vet: they can hide the signs your vet needs to see, and giving both together is dangerous.",
            "Save two numbers in your phone: your vet and the nearest equine hospital. Know who can lend a trailer at night."]


# ------------------------------ NUTRITIONAL ------------------------------
@rule("HN01", "nutritional", "Forage first", "Always", ["E03", "E17", "E24"])
def hn01(c):
    f, fo = c.s.get("feeding") or {}, c.r.get("forage") or {}
    out = ["Horses are built to eat fiber for most of the day. Hay or grass should make up most of the diet; grain is an extra, not the base."]
    if c.months < 24:
        out.append(f"Growing horses do best with good forage always on offer, plus a feed made for growth if your vet or nutritionist advises it.{R}")
    elif f.get("hay_low_lb"):
        out.append((f"**Target for {c.name}:** about **{f['hay_low_lb']}-{f['hay_high_lb']} lb of hay a day**, " + ("weighed, as part of a weight-loss plan." if f.get("loss") else "or the same worth of grass.")))
    st, pct = fo.get("status"), fo.get("pct_dm")
    if st == "ok" and pct is not None and c.months >= 6:
        low = pct < c.r.get("forage_target_pct", 1.5)
        out.append(f"You feed about {fo['hay_lb']:g} lb a day. That is {'**below** the minimum' if low else 'enough'} for {c.his} weight." + (" Raise it over 10 days." if low else ""))
    elif st == "unknown" and fo.get("why"):
        out.append(f"We couldn't check the amount because {fo['why']}. " + ("Weigh a few flakes with a luggage scale." if "flake" in fo["why"] else "Use body condition as your guide."))
    return out


@rule("HN02", "nutritional", "Grain and concentrate", "Any grain or concentrate fed", ["E07", "E29", "E28"])
def hn02(c):
    if c.a.get("grain_units") not in ("lb a day", "scoops a day"):
        return None
    f, pct = c.s.get("feeding") or {}, c.r.get("grain_meal_pct")
    out = [f"Keep each grain meal under **{f['grain_meal_max_lb']:g} lb** for {c.name} (0.5% of body weight). Bigger meals let starch spill into the hindgut, which can set off colic or laminitis." if f else "Keep each grain meal small: under 0.5% of body weight."]
    if pct and pct > 0.5:
        out.append(f"{c.his.capitalize()} meals are larger than that now. Split the ration over more meals, or swap part of it for forage.{R}")
    if c.a["grain_units"] == "scoops a day":
        out.append("A scoop is a size, not a weight. Weigh one scoop of your feed once, then write the weight on the bin.")
    if c.sugar_risk:
        out.append(f"At {c.his} weight or risk level, {c.name} probably doesn't need grain at all. A ration balancer can cover vitamins and minerals.{R}")
    return out


@rule("HN03", "nutritional", "Weight-loss plan", "Overweight or obese, not in foal, nursing or under 2", ["E17"])
def hn03(c):
    if (c.r.get("bcs") or 0) < 7 or c.preg or c.months < 24:
        return None
    f = c.s.get("feeding") or {}
    out = [f"{c.name} is carrying too much weight. Aim to lose **{f['loss_low_lb']}-{f['loss_high_lb']} lb a week** (0.5-1% of body weight), no faster." if f.get("loss_low_lb") else f"{c.name} is carrying too much weight. Aim to lose 0.5-1% of body weight a week, no faster.",
           "**How:** weigh the hay, stop grain and sugary treats, feed a balancer for vitamins and minerals, and limit grass. Bring changes in over 1-2 weeks.",
           "Soaking hay in water before feeding lowers its sugar. In warm weather keep it to 1-2 hours so it doesn't spoil.",
           f"**Never starve a fat {c.kind}.** Ponies and miniatures in particular can become very ill if food is cut too hard. Make the plan with your vet.{R}"]
    return out


@rule("HN04", "nutritional", "Thin horse: feed up safely", "Thin, very thin or extremely thin", ["E14", "E06", "E25"])
def hn04(c):
    b = c.r.get("bcs")
    if not b or b > 3:
        return None
    if b <= 2:
        return [f"{c.name} is very thin. **Have a vet see {c.him} before you change the feed.** Feeding too much too fast can be dangerous.",
                "Vets usually start with small meals of alfalfa hay every few hours, then build up over about 10 days. **No grain at the start**, and no dewormer until the vet says so.",
                f"Because of this, we don't show a feeding target.{R}"]
    return [f"{c.name} is thin. Check teeth, worms and pain first, since more feed won't fix those.",
            f"Then add forage before grain: free-choice good hay, or some alfalfa. A gain of about half to three-quarters of a pound a day is a sensible pace.{R}"]


@rule("HN05", "nutritional", "Grass and grazing muzzles", "Pasture fed", ["E17", "E40"])
def hn05(c):
    if "Pasture" not in (c.a.get("forage_types") or []):
        return None
    out = []
    if c.r.get("risk_grazing"):
        tested = c.a.get("insulin_test") == "Within 12 months"
        out.append(f"{c.name} is at raised risk of laminitis" + (" and has open access to grass" if tested else f", and {c.his} insulin hasn't been tested in the last year, so even a short time on grass may not be safe") + f". **Change this first:** use grass-free turnout and weighed hay, and have your vet check {c.him} before any grazing.{R}")
    elif mapping.insulin_risk(c.a):
        out.append(f"{c.name} is at raised risk of laminitis, and you already limit {c.his} grass. Keep it up, and ask your vet before allowing more.{R}" if mapping.grazes(c.a) else f"{c.name} is at raised risk of laminitis. Keep {c.him} off grass until your vet agrees.{R}")
    else:
        out.append("Grass is the most natural feed. Bring horses onto spring grass slowly, starting with short spells and adding a little each day.")
    out.append("A grazing muzzle lowers grass intake but doesn't stop it: muzzled horses still eat a good part of their usual amount. Check the fit daily and make sure your horse can drink.")
    return out


@rule("HN06", "nutritional", "Water and salt", "Always", ["E03", "E28", "E40"])
def hn06(c):
    f = c.s.get("feeding") or {}
    out = [f"**Water:** " + (f"about **{f['water_gal_min']:.0f}-{f['water_gal_max']:.0f} gallons a day**" if f.get("water_gal_max") else f"at least **{f['water_gal_min']:g} gallons a day**") + f" for {c.name}, more in heat" + (". Nursing takes more than twice the usual amount." if c.nursing else " and in work." if c.months >= 24 else ".") if f else "**Water:** fresh water at all times, more in heat and in work."]
    if c.r.get("water_gaps"):
        out.append(f"{c.name}'s water isn't always available. Even 1-2 hours without it raises the risk of colic, so fix this first. In winter, use a heated bucket or break ice several times a day.")
    if f.get("salt_oz"):
        out.append(f"**Salt:** about {f['salt_oz']:g} oz a day in total. Offer plain loose salt or a block so {c.he} can take what {c.he} needs." + (f" {c.name} has none now." if c.r.get("no_salt") else ""))
    else:
        out.append("**Salt:** offer plain loose salt or a block." if (c.r.get("bcs") or 5) > 2 else "**Salt:** wait until your vet says so while your horse is this thin.")
    return out


@rule("HN07", "nutritional", "Ration balancer", "Little or no grain, with no balancer, 6 months or older", ["E17", "E37"])
def hn07(c):
    if c.a.get("balancer") == "Yes" or c.a.get("grain_units") != "None fed" or c.months < 6 or (c.r.get("bcs") or 5) <= 2:
        return None
    return [f"Hay alone can be short of some vitamins, minerals and protein. A **ration balancer** fills the gap in a small daily amount, without many calories.{R}", "A hay test (your extension office can help) shows what's missing."]


@rule("HN08", "nutritional", "Feed safety", "Always", ["E15", "E33"])
def hn08(c):
    return ["**Never feed cattle, poultry or other livestock feed.** Some contain additives called ionophores (such as monensin) that kill horses in tiny amounts. Store feeds apart, and label the bins.",
            "Keep the feed room locked with a horse-proof latch. A horse that breaks into the grain needs a vet at once, even if it looks fine.",
            "Throw away moldy or dusty hay and feed."]


@rule("HN09", "nutritional", "Changing feeds", "Always", ["E28", "E29"])
def hn09(c):
    return ["Change hay, grain or pasture **over about 10 days**. Start with a quarter new and three quarters old, then raise the share step by step.",
            "Colic risk is higher for about two weeks after any change, so watch manure and appetite."]


@rule("HN10", "nutritional", "Feeding an older horse", "15 years or older", ["E25", "E05", "E37"])
def hn10(c):
    if not c.senior:
        return None
    out = ["Worn or missing teeth make long hay hard to chew. If you see dropped feed or long stems in the manure, ask about soaked hay cubes or a complete senior feed.",
           f"A little extra cover (body condition 6) is fine for an older horse going into winter, unless {c.he} is prone to laminitis.{R}"]
    return out


@rule("HN11", "nutritional", "Feeding a foal or growing horse", "Under 2 years", ["E37", "E13"])
def hn11(c):
    if c.months >= 24:
        return None
    out = []
    if c.months < 6:
        out.append(f"Milk is {c.name}'s main food for the first months. {c.He} will start to nibble hay and feed next to the mare.")
        out.append(f"Wean slowly, at around 4-6 months, on a plan from your vet.{R}")
    else:
        out.append("Growing horses need the right balance of protein and minerals, not just more calories.")
    out.append(f"Aim for **steady growth**, never fat. Fast growth can harm young joints. We don't set a calorie number at this age: ask your vet or an equine nutritionist.{R}")
    return out


@rule("HN12", "nutritional", "Feeding a mare in foal or nursing", "Mare in foal or nursing", ["E03", "E13", "E06"])
def hn12(c):
    if not c.preg:
        return None
    out = []
    if c.infoal:
        out.append(f"For the first 7 months or so, {c.name} can stay on her usual ration. Her needs rise in the last 3-4 months, when the foal grows fastest, so ask your vet about a broodmare feed or balancer.{R}")
    if c.nursing:
        out.append(f"Nursing takes about twice the energy of a resting mare in the first two months. Good hay at all times, plus a broodmare feed, helps her keep weight on.{R}")
    out.append("**Don't diet her**, even if she looks round. A body condition of 6-7 suits a broodmare. We don't show a calorie number or a weight-loss plan now.")
    return out


@rule("HN13", "nutritional", "Find the body condition", "Body condition not sure", ["E05", "E06"])
def hn13(c):
    if c.a.get("body_condition") not in (None, "Not sure"):
        return None
    return ["We need body condition to score nutrition. Run your hand flat along the ribs: you should **feel** them easily but not **see** them. The ideal is 5 on a scale of 1 to 9.",
            "Thick winter coats hide weight, so use your hands, not your eyes. Ask your vet or farrier to score it with you."]


@rule("HN14", "nutritional", "Appetite", "Eating less, or dropping feed", ["E25", "E19"])
def hn14(c):
    if c.a.get("appetite") != "Eating less" and "Dropping chewed feed" not in c.sel:
        return None
    return [f"A horse that eats less, or drops feed, often has sore teeth, ulcers or early illness. Don't tempt {c.him} with more grain; have {c.him} checked.{R}"]


# ------------------------------ ACTIVITY ------------------------------
@rule("HA01", "activity", "Turnout", "Always, unless on vet-ordered rest", ["E24", "E23", "E36"])
def ha01(c):
    if c.rest:
        return None
    h, t = c.r.get("turnout_hours", c.a.get("turnout_hours")), c.s["activity_target_hours"]
    out = [f"Horses are made to walk and graze for much of the day. Aim for **at least {t} hours loose outside**, and more if you can. The exact number is our working target, not a proven figure.{R}"]
    if h not in (None, ""):
        out.append(f"{c.name} gets about {float(h):g} hours. " + ("That's a good amount." if float(h) >= t else "Add an hour or two at a time, or try overnight turnout in summer."))
    if c.r.get("risk_grazing"):
        out.append(f"Keep the hours but change the place: because of {c.his} laminitis risk, a dry lot or track without grass is safer than open pasture.{R}")
    if c.a.get("turnout_space") in ("Small paddock or run", "No turnout"):
        out.append("In a small space, a second hay pile, a walk in hand or a longer track gives more reason to move.")
    return out


@rule("HA02", "activity", "Building fitness", "2 years or older and in work", ["E37"])
def ha02(c):
    if c.preg or c.rest or c.hold or c.a.get("work_level") not in mapping.RIDDEN:
        return None
    return [f"Warm up with 10 minutes of walking and cool down the same way. After a break, start with walking and build up over several weeks.{R}", "Change one thing at a time: longer, faster or steeper, never all three.",
            "Heat, swelling or stiffness the next day means it was too much."]


@rule("HA03", "activity", "Exercise for weight loss", "Overweight, sound, 2 or older, not in foal or nursing", ["E17"])
def ha03(c):
    if (c.r.get("bcs") or 0) < 7 or c.preg or c.rest or c.hold or c.months < 24:
        return None
    if "Laminitis (ever)" in c.conds:
        return [f"{c.name} has had laminitis. **Ask your vet and farrier before any exercise plan.** Once the feet are stable, vets often suggest easy work on soft ground, more than 30 minutes, more than 3 days a week. Stop at any sign of soreness.{R}"]
    if "Arthritis or lameness" in c.conds or "Lame at the walk" in c.sel:
        return ["Movement helps weight loss, but a lame horse needs a vet's plan first."]
    return [f"Movement helps the body handle sugar, even before the weight comes off. Build up to more than 30 minutes of trot and canter work on most days of the week.{R}",
            "Not riding? Lunging, long-lining, ponying from another horse and brisk hand-walking on hills all count."]


@rule("HA04", "activity", "When not to exercise", "Always", ["E11", "E04", "E37"])
def ha04(c):
    out = ["Don't work a horse that is lame, sore in the feet, feverish, coughing or off its feed. Call your vet first."]
    if c.rest:
        out.insert(0, f"{c.name} is on **vet-ordered rest**. Follow your vet's plan, not the general advice in this report. Ask when hand-walking and turnout can start again.")
        out.append("While resting: cut grain, keep hay in front of " + c.him + ", keep a companion in sight, and pick up the feet daily.")
    return out


@rule("HA05", "activity", "Young horses", "Under 4 years", ["E37", "E23"])
def ha05(c):
    if c.months >= 48 or c.hold:
        return None
    if c.months < 24:
        return [f"Free play in a safe field with other horses is all the exercise {c.name} needs. No lunging in tight circles and no riding at this age.{R}", "Short daily handling (leading, standing, lifting feet) for a few minutes is plenty."]
    return [f"Joints and backs are still growing. Keep sessions short and varied, with no tight circles, and ask your vet before starting harder work.{R}"]


@rule("HA06", "activity", "Older horses", "15 years or older", ["E37"])
def ha06(c):
    if not c.senior or c.preg or c.hold:
        return None
    return [f"Movement keeps older horses comfortable. Steady turnout and light, regular work beat hard work once a week. Give a longer warm-up.{R}", f"A retired horse loses no points in this score: turnout is what counts."]


@rule("HA07", "activity", "Mare in foal or nursing", "Mare in foal or nursing", ["E37"])
def ha07(c):
    if not c.preg:
        return None
    out = [f"Activity isn't scored while {c.name} is {c.preg_words}. Daily turnout on safe, level ground is the best exercise for her."]
    if c.infoal and not c.hold:
        out.append(f"A mare used to light riding can often go on through early and mid pregnancy if your vet agrees. Stop ridden work in the last months, and never start hard new work.{R}")
    if c.nursing:
        out.append(f"Turn mare and foal out together, with a quiet group or on their own at first. Save ridden work for later.{R}")
    return out


@rule("HA08", "activity", "Heat", "Always", ["E04"])
def ha08(c):
    ridden = c.a.get("work_level") in mapping.RIDDEN and not (c.preg or c.rest or c.hold)
    return ["Ride in the cool of the day. Offer water before, during and after work." if ridden else "On hot days give shade, moving air and extra water, and feed in the cooler hours.",
            "**Overheated?** Stop, find shade, and run cool water over the whole body without stopping. Don't lay wet towels on the horse. Stop cooling at about 101-102°F.",
            "A temperature of 103°F or more in a hot, weak horse is an emergency."]


@rule("HA09", "activity", "Exercise plan", "Neurological disease, tying up, chronic foot problems or a heart murmur on file", ["E42"])
def ha09(c):
    if not c.hold:
        return None
    return [f"**Your vet should set {c.name}'s exercise plan.** Don't start or increase work until they have reviewed it.", f"This is because of: {', '.join(x.lower() for x in c.hold)}."]


# ------------------------------ BEHAVIORAL ------------------------------
@rule("HB01", "behavioral", "Company", "Always", ["E23", "E24"])
def hb01(c):
    out = ["Horses are herd animals. They feel safe when they can see, touch and groom another horse. Living alone raises stress and the risk of repeated habits such as weaving."]
    v = c.a.get("company")
    if v in ("No contact", "Can only see other horses"):
        out.append(f"{c.name} has no touch contact with other horses. A steady companion, a shared fence line or a barn where {c.he} can be turned out with others would help most." + (" Ask your vet before mixing a stallion with others." if c.stallion else "") + R)
    elif v:
        out.append(f"{c.name} has contact with other horses. Keep the group steady: constant changes cause fights.")
    out.append("**Meeting a new horse:** keep newcomers apart at first, let them meet over a safe fence, then turn out in a large space with several hay piles.")
    return out


@rule("HB02", "behavioral", "Stall habits", "Any of cribbing, weaving, stall walking or wood chewing", ["E23", "E24", "E19"])
def hb02(c):
    v = c.r.get("vices") or []
    if not v:
        return None
    out = [f"{c.name} shows {_j([x.lower() for x in v])}. These habits are a sign of stress, too little forage or too much time in a stall. {c.He} isn't being naughty.",
           "**What helps:** more turnout, hay for more of the day, less grain and sweet feed, and touch contact with other horses."]
    if "Cribbing or wind-sucking" in v:
        out.append(f"A cribbing collar may reduce the habit but doesn't fix the cause, and a poor fit causes sores. Ask your vet about ulcers and teeth.{R}")
    if "Weaving" in v or "Stall walking" in v:
        out.append("A window, a view of a neighbor or a stall mirror helps some horses. Skip anti-weaving grills: they add frustration.")
    if "Wood chewing" in v:
        out.append("Wood chewing usually means not enough roughage. Raise the hay first.")
    return out


@rule("HB03", "behavioral", "Rule out pain first", "Always", ["E23", "E32", "E25"])
def hb03(c):
    out = ["When a horse's behavior changes, **think pain before training**. Common causes are sore teeth, back, feet or stomach, and a saddle that doesn't fit."]
    if c.a.get("behavior_change") == "Yes" or "New behavior when ridden or handled" in c.sel:
        out.append(f"You've noticed a change in {c.name}. Stop riding until your vet has looked at {c.him}.{R}")
    return out


@rule("HB04", "behavioral", "Biting, kicking, bucking or rearing", "Any of these reported", ["E23", "E37"])
def hb04(c):
    d = c.r.get("dangerous") or []
    if not d:
        return None
    return [f"You reported {_j([x.lower() for x in d])}. People get badly hurt this way, so put safety first: wear a helmet and boots, and don't let children handle {c.him}.",
            f"Have your vet check for pain, then work with an experienced trainer. **Punishment doesn't solve it** and can make fear worse.{R}"]


@rule("HB05", "behavioral", "Catching, loading and farrier manners", "Hard to catch, load or shoe", ["E23"])
def hb05(c):
    if not c.r.get("hard_to_handle"):
        return None
    return ["Go back to small steps with a reward at each one: approach, touch, treat, walk away. Do it on days when nothing else happens.", "**Trailers** are dark, noisy and unsteady, so fear is natural. Practice with the ramp down and no trip planned.",
            f"Lift and hold each foot for a few seconds a day, so the farrier's visit is nothing new. If {c.he} suddenly resists, check for pain."]


@rule("HB06", "behavioral", "Mare behavior", "Mare in foal, nursing or in season", ["E23", "E37"])
def hb06(c):
    if not c.repro:
        return None
    if c.repro == "season":
        return [f"In season, {c.name} may be distracted, squeal or urinate often. Keep training short and calm. If she seems sore over the back or flanks, tell your vet.{R}"]
    out = []
    if c.infoal:
        out.append(f"Keep {c.name} in a calm, steady group. Avoid new horses, long trips and rough field mates, most of all in the last months.{R}")
    if c.nursing:
        out.append("A mare may guard her foal fiercely for the first few days. That is normal and fades. Move slowly, and don't stand between them. If she attacks or refuses the foal, call your vet.")
    return out


@rule("HB07", "behavioral", "Stallion handling", "Stallion or colt", ["E23", "E26", "E37"])
def hb07(c):
    if not c.stallion:
        return None
    if c.months < 12:
        return [f"Teach {c.name} manners early: no nipping, no pushing. Keep him away from fillies and mares as he nears a year old.{R}"]
    return [f"Stallions need experienced handlers, strong fencing and their own safe housing. Never leave {c.name} loose near mares.", f"He still needs company: a view of others, a shared safe wall or a calm companion chosen with your vet or trainer.{R}"]


# ------------------------------ HYGIENE ------------------------------
@rule("HH01", "hygiene", "Farrier", "Always", ["E08"])
def hh01(c):
    n = c.r.get("farrier_weeks")
    out = ["Book the farrier **every 6-8 weeks** in the growing season, and at least every 12 weeks in winter, barefoot or shod."]
    if n is not None and n > 8:
        out.append(f"{c.name}'s last visit was {n:g} weeks ago, so book one now. Long toes strain the legs and let cracks start.{R}")
    elif n is not None:
        out.append(f"{c.name}'s last visit was {n:g} week{'s' if n != 1 else ''} ago. Set the next date before the farrier leaves.")
    if c.months < 12:
        out.append(f"Ask your farrier and vet to look at a young horse's legs early: some problems are easier to correct in the first months.{R}")
    return out


@rule("HH02", "hygiene", "Daily hoof care", "Always", ["E08", "E37"])
def hh02(c):
    out = [f"Pick out the feet daily, and before and after riding. Look for stones, nails, cracks, heat and loose shoes.{R}", "A black, bad-smelling ooze by the frog is **thrush**. Clean, dry footing is the main cure. Ask your farrier or vet if it doesn't clear or your horse is sore.",
           "**A nail in the foot?** Don't pull it out. Call your vet."]
    if c.r.get("hoof_picking", 9) < 3:
        out.append(f"{c.name}'s feet are picked out about {c.r['hoof_picking']:g} times a week. Link it to feeding time to make it a habit.")
    return out


@rule("HH03", "hygiene", "Dental care", "Always", ["E25"])
def hh03(c):
    if c.months < 60:
        out = [f"Young horses need more dental checks than adults: in the first month, at 3 months, then **every 6 months until age 5**. {c.name} is in that group."]
    else:
        out = ["Horse teeth keep erupting for life and wear into sharp points. Your vet should check them **once a year** and file (float) them when needed."]
    if c.r.get("dental_months", 0) > 12:
        out.append(f"{c.name}'s dental exam is overdue. Ask to have it done with the next vaccines.")
    out.append("**Signs of trouble:** dropped balls of feed, long stems in the manure, head tilting or tossing, bad breath, one-sided nose discharge or weight loss.")
    return out


@rule("HH04", "hygiene", "Grooming", "Always", ["E37"])
def hh04(c):
    out = [f"Brush at least a few times a week, and always before tacking up. Use the time to feel for heat, swelling, ticks, cuts and new lumps.{R}"]
    if c.r.get("grooming", 9) < 1:
        out.append(f"{c.name} is groomed less than once a week. Even 10 minutes helps you spot problems early.")
    return out


SKIN = {"Itching or rubbed mane and tail": "**Rubbed mane and tail** often means sweet itch, an allergy to midge bites. Bring your horse in when midges are busiest, and use fly gear.",
        "Crusts or scabs on the back": "**Crusts along the back** can be rain rot. Keep the coat dry and clean, and don't share brushes or pads.",
        "Sores on the heels or pasterns": "**Sores on the heels** (scratches) come from mud and wet. Move to dry ground and keep the legs clean and dry.",
        "Round bald patches": "**Round bald patches** may be ringworm, which spreads to people. Wear gloves, keep brushes separate and call your vet.",
        "Sunburn on pink skin": "**Sore pink skin** can be plain sunburn or a sign of a plant or liver problem. Shade the skin and ask your vet.",
        "New lump": "**A new lump** should be seen by your vet, most of all if it grows, bleeds or sits where the tack goes."}


@rule("HH05", "hygiene", "Skin trouble you noticed", "Any skin problem reported", ["E34"])
def hh05(c):
    m = [SKIN[x] for x in (c.a.get("coat_skin") or []) if x in SKIN]
    if not m and "Itching or hair loss" in c.sel:
        m = ["Itching has many causes: insect bites, lice, mites, ringworm or allergy. Your vet can find out which."]
    return m or None


@rule("HH06", "hygiene", "Eyes", "Always", ["E09", "E04"])
def hh06(c):
    return ["Look at both eyes daily. A half-shut, cloudy or swollen eye is an emergency: **call an emergency vet now**, because eyes get worse fast.", "Meanwhile use a fly mask or a dark stall, and no leftover ointment."]


@rule("HH07", "hygiene", "Tack fit", "Ridden or driven horse", ["E32"])
def hh07(c):
    if c.a.get("work_level") not in mapping.RIDDEN:
        return None
    out = ["Check the saddle with no pad under it. It should sit level, clear the spine, and leave about two fingers of room at the withers.", "After a ride, look for even sweat marks. Dry patches show where it presses.",
           "Backs change with age, weight and fitness, so check again several times a year."]
    if c.r.get("tack_never"):
        out.append(f"{c.name}'s saddle fit has never been checked. Book a saddle fitter.")
    return out


@rule("HH08", "hygiene", "Flies and insects", "Always", ["E31", "E34", "E16"])
def hh08(c):
    out = ["A well-fitting fly mask, sheet and boots protect all day. Sprays lose their effect within about 4 hours.", "Check fly gear daily for rubs. Clear manure and standing water, where insects breed."]
    if c.r.get("no_fly_control"):
        out.append(f"{c.name} has no fly control now. Start with a fly mask.")
    return out


@rule("HH09", "hygiene", "Shelter and blankets", "Always", ["E27"])
def hh09(c):
    out = ["Every horse needs a dry place out of wind, rain and sun. Rain chills a horse more than dry cold does.",
           "**Blanket when** there is no shelter and it's below 5°F, or when your horse is wet-weather exposed, clipped, thin, very young, very old or new to the cold. Never put a blanket on a wet horse.",
           "Take blankets off often to check for rubs and weight loss."]
    if c.r.get("no_shelter"):
        out.append(f"{c.name} has no shelter. A three-sided shed or a solid windbreak would help. Until then, use a waterproof blanket in cold rain.{R}")
    return out


@rule("HH10", "hygiene", "Care for a mare in foal or nursing", "Mare in foal or nursing", ["E37", "E13"])
def hh10(c):
    if not c.preg:
        return None
    out = [f"Keep farrier and grooming visits going, but keep them short and calm. Let {c.name} rest between feet.{R}", "Ask your vet before using any fly spray, medicated shampoo or dewormer on her."]
    if c.infoal:
        out.append("Get a clean, roomy, well-bedded stall or a clean grass paddock ready a few weeks before the due date.")
    if c.nursing:
        out.append("Keep the stall clean and dry, and check the foal's navel daily for heat, swelling or wetness.")
    return out


@rule("HH11", "hygiene", "Private-area care", "1 year or older (udder for mares, sheath for males)", ["E30"])
def hh11(c):
    if c.months < 12:
        return None
    if c.a.get("sex") == "Mare":
        return ["Check between the halves of the udder while grooming. Wipe away dirt and sweat with warm water and a soft cloth." + (" While she is nursing, leave the teats alone unless your vet says otherwise." if c.nursing else ""), "Call your vet about heat, hard swelling, discharge or sores."]
    return ["Look at the sheath at least once a year. If there is a lot of buildup, clean it with warm water and a mild sheath cleaner, about every 6-12 months. No harsh soap.",
            "A hard lump of buildup (a \"bean\") near the tip can block urine. Call your vet about swelling, a bad smell, bleeding, or trouble urinating. Some horses need light sedation for this."]
