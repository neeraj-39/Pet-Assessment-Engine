# Reference scorecard vs. engine output (delta report)

Reference: Abhishek's "Dog sample health scorecard.docx" (Milo, Golden Retriever, 7 pages).
Engine output checked: `output/milo-scorecard.html` (20 Dec 2026), plus Coco, Pugsley and Rex.
Lock: `tests/test_engine.py::test_reference_sections_never_disappear` fails if any section below goes missing for five very different dogs. The list lives in `engine/dog/scorecard.py` (`REQUIRED`).

## Kept from the reference (same order)

| Part | Sections | Status |
|---|---|---|
| Top | Before you read this report (disclaimer, word for word), score sentence, Overall Care Score, bars vs. healthy peer, What's pulling the score down, Have a specific health question | Kept |
| Medical | Core vaccines, Lifestyle vaccines, Heartworm, Joints, Flea & tick protection, Routine care, Yearly heartworm and tick-borne disease screening, Breed watch list, Key vaccines and timing, Spay / neuter (always shown), Something specific going on?, Make it easier on you, Training videos, Trusted brands | Kept |
| Nutritional | Daily calories, Daily nutrient minimums, Weight, Fresh/wet/dry pros and cons, How much to feed: pick one, Water, Treats, Good treats vs. never give, Homemade meals, Easy homemade toppers, Trusted websites, CTA, reminders, videos, brands | Kept |
| Activity | How much, Practical ways to do it, Sample day, Adjust activity for joint conditions and age, CTA, reminders, videos, brands | Kept |
| Behavioral | Training, Potty breaks, Toys to keep busy, Safe vs. unsafe toys, When home alone, Safe leashes/collars/harnesses, Safe bark control, CTA, reminders, videos, brands | Kept |
| Hygiene | Grooming table, Dental care step by step, Healthy skin & coat, When skin needs a vet, CTA, reminders, videos, brands | Kept |
| Footer | Not-a-diagnosis note, Sources, copyright, data-as-of | Kept |

## Changed on purpose (from Abhishek's list and the 19 Dec review meeting)

1. **Red and blue dots and their legend removed** everywhere (switch: `SHOW_REVIEW_DOTS` in `engine/render.py`).
2. **"What you told us" box** added to each area, before "Why" and the recommendations, so the owner's answers and our advice are separate.
3. **Reading-time line** in the header ("Full report: about 30-40 minutes to read. The summary on this first screen takes about 2 minutes.").
4. **Puppy series column and puppy paragraph** in Key vaccines only when the dog is under 1 year.
5. **When home alone** shown only when the dog has alone/stress behaviors, a High or Very High activity level, or is alone more than 8 hours (per Abhishek's note).
6. **Brand table** uses the brands named in the meeting: Hill's Science Diet, Royal Canin, Blue Buffalo, The Farmer's Dog (Purina Pro Plan from the reference is out). Recipes match the dog's size; amounts in cups and grams from each label's kcal (`engine/dog/data/brand-picks.csv`, sources and dates in the file). Puppies get "use the bag's puppy chart". The Farmer's Dog shows "order for N kcal/day" because it ships pre-portioned.
7. **Urgency verdict and findings** (from the senior's #12345 decision) sit just after the disclaimer. A U1 emergency still replaces the whole report.
8. **Care plan section folded in**: its rows now appear as "Choosing a food" and "Supplements" cards in Nutritional, and Heartgard size, stool tests and wormer cautions in Routine care. No separate section 6.

## Changed after Dr. Anil's review (22-23 Dec 2026)

1. **Split antler removed** for every dog, with the antler brand link. The dental steps are now water additive, one VOHC-accepted chew and daily brushing.
2. **Omega-3 amounts removed.** Owners see "ask your vet".
3. **Weight card** shows the body condition score, percent over, ideal weight and excess weight.
4. **Heat, pregnancy or nursing section** added to Medical when the owner ticks it.
5. **Spay / neuter** shows only the dog's own sex, a suggested age for 10 more breeds, and the health risks of staying intact.
6. **Yearly blood screen** card renamed "Yearly heartworm and tick-borne disease screening".
7. **Sections start closed on screen**; PDFs and printouts show everything.
8. **Tiny puppies** get a card on small, frequent meals and low blood sugar.

## Personalised per dog (the reference shows Milo's values)

Cups and grams, calories, water, treat budget and sample treat day, vaccine "For <name>" line, spay/neuter "For <name>" line (sex, size, status, pregnancy), UC Davis ages (Golden Retriever table plus 10 more breeds; others get a pointer to the study), activity ideas by size, group and flat face, sample day minutes, kneecap row for small breeds, coat-type grooming rows, leash advice for small or flat-faced dogs, skin risks from the breed table, and the reminder lists.

## Still different from the reference

- **Length**: the HTML prints to about 18-20 A4 pages against the reference's 7 Word pages, mainly because cards use more padding. Content volume is similar (about 7,800 words vs. 7,400).
- **Sources list**: shows the engine's reference library entries, not the reference document's 13 entries with read status.
- **Links**: training videos and most brand products are "coming soon" (same as the reference); only the FURminator link is live.
- **Brand disclosure note** ("no paid placement / partner") is kept as plain text, now without the blue dot.
