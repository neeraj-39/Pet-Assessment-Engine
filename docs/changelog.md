# Changelog and notes

Newest first. The second part holds the working notes for each animal. How to run the engine is in the [README](../README.md).

# Changes

## 31 December 2026: new scorecard design, and no internal wording
No score, rule or urgency level changed.
- **Design:** every report now uses the "Assessment Scorecard Final" design, for all 14 animals. Each run writes a full report and a phone version. The code is in engine/design/; engine/render.py keeps the fixed text.
- **Cover:** the owner's photo (`--photo`, `"photo"` in the answers, or `content["pet"]["photo"]`), or a drawing of the animal.
- **Left out, as in the design:** the reading time, the "Milo scores 71 out of 100, 16 points below..." sentence, and sections that start closed. In the phone version the topics open and close, and High or Medium signs always start open.
- **Sources:** our own review documents and Dr. Anil's reviews are no longer listed, nor are the notes about how each source was checked. Both stay in the reference libraries.
- **Wording:** "Healthy peer" is now "Healthy dog" (or cat, horse, ...), "Main driver" is "Main reason", "Weight %" is "Share of score", "Bands" is "Score guide", and "Our draft target" is "A good target".
- **Removed lines:** "Score method and weights pending vet-panel approval", "Naming brands needs a disclosure before launch" and "recipe content needs vet-panel and legal sign-off before launch". **All three are still open for us to do before launch.**
- **Body condition question:** the file path left the help text; the app finds the picture in the field's `picture` key.
- **Tests:** the dog, cat and horse fingerprints now cover what the report says, not how it looks.

## 30 December 2026: folders tidied
Nothing in the rules, scores or wording changed: every example scorecard is identical before and after.
- The dog files moved from engine/ to engine/dog/, like every other animal. engine/exotic/ is now engine/shared/.
- One engine/shared/food_lookup.py replaces 11 copies. Dog, cat and horse keep their own.
- Dog examples moved to examples/dog/, make_samples.py to tools/.
- docs/clinical-review/ holds only the latest review document for each animal. Older versions, sample PDFs and copies of the reference libraries are gone.

## Vet changes, 30 December 2026 (rabbit, guinea pig, hamster)
Dr. Anil's review of Small Mammals v1.0 (29 December 2026) is applied. Logic document: Small Mammals v1.1. His review is source RB17, GP16 and HS14.
Rabbits: fewer or smaller droppings and any straining are U1; `run_space` replaces `out_hours` (no 4-hour target); `flea_product`; sex "Not sure". Guinea pigs: vitamin C 10-25 mg per kg
(30 when growing, pregnant, nursing or ill), cage size by number (mapping.cage_need), 65-75°F. Hamsters: 775 sq in, wheels 12 / 10 / 8 inches, food by kind (mapping.FOOD_G, `food_grams`), no exercise balls.
All three: `conditions` = active, `past_conditions` = resolved (small.ever checks both), and a body condition picture guide in engine/<animal>/data/<animal>-bcs-picture-guide.png.
Older answers files still run, but a rabbit file with only `out_hours` gets no activity score.

## Changes of 29 December 2026 (Dr. Anil's answers of 28 December, dogs; medicine words also for cats)
Medicine words are read in context (urgency.med_context, shared by dogs and cats): accident, overdose or human medicine given stops; plainly prescribed carries on; unclear asks MED_QUESTION.
Crosses: the owner picks the grown size, as for mixed breeds (mapping.profile). The parents' weights are never averaged. Health risks and MDR1 still use both parents.
Active cancer, basic version, dogs only (mapping.active_cancer, rule M17): the vet's or oncologist's plan comes first, and no calorie number or weight-loss advice is shown.
Cats: typed "won't eat" with weakness, repeated vomiting or yellow gums stops, like the "Is your cat eating?" question.

## Cat Clinical Review v1.2 (Dr. Anil, 24-25 December 2026)
"Is your cat eating?" comes first on screen 2 and decides the band (mapping.hours_not_eating); a cat that needs a vet today for not eating gets no body score, weight or
calorie number. Any straining to pee is an emergency. New: yellow gums, retching with no hairball, deworming (CM16), heat in the last two months, 11 weight rules, ideal weight
to one decimal place, picture guide (data/cat-bcs-picture-guide.png), Purina Pro Plan and a Fancy Feast wet pick. Scratching and night activity cost no points; litter boxes cost 2.
Kitty must stay 70/100. Older answers files ("Not eating", "Hasn't eaten anything in 24 hours") still work.

## Vet changes, 23 December 2026 (cat, and U2 wording)
"See a vet today" now reads "See a vet today (in-person or tele-advisory)" for dogs and cats (urgency.BANDS["U2"]); U1 is unchanged.
The dog changes were carried over to engine/cat/: three body-condition checks and the ideal-weight formula (mapping.bcs, weight_estimate), 1.0 x RER for
weight loss, the nine weight rules, heat / pregnancy / nursing care (scorecard.REPRO_CARE, urgency.REPRO_SIGNS), the wider typed-word list, Merck signs and
concern points. Logic document: Cat Clinical Review v1.2. Tests: tests/test_vet_review_cat.py.

Later decisions (23-24 December, dogs): "Was she in heat in the last two months?" (recent_heat; signs after heat are U2), no tips by sign, no read status in the
report, and a question for medicine words (urgency.med_word, med_pending; fields med_check and med_check_notes): prescribed carries on, anything else stops.
Breed watch list (M09) comes from data/dog-breed-health.csv; mixed breeds, doodles and the Affenpinscher use one general checklist. Medicine sensitivity (M10)
follows Dr. Anil's MDR1 table (mapping.MDR1_TABLE). "Not eating and collapsed" now stops the assessment (urgency.negated).

## Dr. Anil's review of the dog engine (22-24 Dec 2026, Clinical Review Dog v2.2 final)
Life stages come from data/dog-breed-ages.csv (senior = 0.75 x lifespan; puppy until growth ends, 10-24 months); mixed breeds use the size groups in mapping.py.
Body condition: three checks (ribs, waist, belly) or a vet's score give BCS 1-9 (mapping.bcs). Older answers files with "body_condition" still work.
Weight rules 1-9 (first match wins, one penalty): mapping.weight_estimate, urgency.findings, rubric.weight_penalty.
Heat, pregnancy and nursing: urgency.REPRO_SIGNS (bands) and scorecard.REPRO_CARE (care steps and vet tables); the question takes more than one answer.
Also: his emergency words, wider parvo rule, tiny-puppy low blood sugar, no antlers, no omega-3 amounts, spay ages by breed (scorecard.UCD_AGE), points for relevant
concerns (urgency.concern_points: numbers PROPOSED), sections that start closed (until 31 Dec 2026). Tests: tests/test_vet_review_dog.py.

# Notes for each animal

## Dog files
| File | What it holds | Clinical team edits? |
|---|---|---|
| engine/dog/inputs.py | Every question, option and cascade (mirrors the Input fields document) | Product |
| engine/dog/mapping.py | App answers to rubric values; life stages; energy factors (marked VALIDATE) | Yes |
| engine/dog/rubric.py | Weights, benchmarks, penalties, calorie maths | Yes |
| engine/dog/rules.py | 47 recommendation rules (cards in the five scored areas) | Yes |
| engine/dog/urgency.py | "Anything worrying you today?" list, U1-U5 urgency findings, verdict, gaps, U1 abort | Yes |
| engine/dog/careplan.py | Care plan: calorie target, nutrition, meal plan, supplements, preventive care, foods to avoid | Yes |
| engine/dog/scorecard.py | Section layout matched to Abhishek's reference scorecard; REQUIRED lists sections that must never disappear | Product |
| engine/dog/report.py | Builds the scorecard content and source list | No |
| engine/render.py | Output format: layout, colours and fixed copy | No |
| engine/dog/data/dog-breeds.csv | 57 breed rows with health risks (draft, unverified) | Yes |
| engine/dog/data/dog-breed-ages.csv | Dr. Anil's 120 breeds: lifespan, senior age, puppy age, adult weight (23 Dec 2026) | Yes |
| engine/dog/data/dog-breed-health.csv | Dr. Anil's family pet guide, 119 breeds: what to watch for, vet checks, home care, when to get help (24 Dec 2026) | Yes |
| engine/dog/data/brand-picks.csv | Brand table (Hill's, Royal Canin, Blue Buffalo, The Farmer's Dog): kcal per cup and kg, source, date checked | Yes |
| engine/dog/data/reference-library.csv | Pet Parent App Reference Library (36 sources; R27 = Clinical Review v1.2) | Yes |

Draft: not clinically validated. The {{red}} and {{blue}} review marks in the rules are never shown.

## Report layout
The report follows "Dog sample health scorecard.docx" (Abhishek, Dec 2026): disclaimer, score summary, then Medical,
Nutritional, Activity, Behavioral and Hygiene, each with What you told us, Why, the reference cards and tables,
Something specific going on?, Make it easier on you, training videos and trusted brands. docs/reference/reference-delta.md
lists what was kept, what changed on purpose and what still differs. Samples: examples/dog/ (coco, pugsley, rex).

## Food calories
The owner enters only the food brand and the exact product name. engine/dog/food_lookup.py finds kcal per cup, can or kg and
the AAFCO life stage: first in engine/dog/data/food-catalog.csv, then by a Claude web search when ANTHROPIC_API_KEY is set
(model via SPENCERA_MODEL). Web results are saved to the catalog with their source link. If the food is not given or
not found, the nutrition area is not scored and the report says why.

## Urgency and care plan (Clinical Review v1.2)
Since 30 December 2026 no report shows a verdict on the first page, for any animal. The signs found are listed in the Medical section under
"Signs to act on", marked High (U1, U2), Medium (U3) or Low (U4, U5), each with what to do. U1-U5 are internal: they stay in the code, the tests and the
vet review documents, and never reach the owner (render.PRIORITY; checked by tests/test_owner_view.py). "Add these for a fuller check" still lists missing answers on the first page.
Any U1 finding aborts the assessment: the owner sees "<name> needs an emergency vet now" and no score or care plan
(internal status assessment_aborted_emergency). Typed answers ("he is not breathing properly") also abort.
In the terminal, picking an emergency sign at "Anything worrying you today?" stops the questions at once.
Calories follow the review document: activity and neuter factors, puppies 3.0 / 2.0, overweight dogs 1.0 x RER
at an estimated ideal weight = current / (1 + 0.1 x (BCS - 5)), seniors x 0.9 (never on a weight-loss plan), a +/-20% range,
and no number for pregnant, nursing or prescription-diet dogs. Older answers files (urgent_signs, single diet,
"More than 10% of daily food" treats) still work.

## Horse (engine/horse/, v0.1-draft)
Pick Horse at the start, or run `python3 -m engine --answers examples/horse/duke-answers.json --json` (output goes to output/horse/).
`python3 -m engine --rules --species horse` prints the horse rule table. Tests: tests/test_horse.py.
Horses and ponies only (miniatures and drafts included); donkeys and mules are turned away. United States, lb and Fahrenheit.
Same module names as engine/cat/. Its own data in engine/horse/data/: horse-breeds.csv (draft, unverified), horse-forage-catalog.csv,
horse-reference-library.csv (E01-E43, each with its link, date checked and the claim it supports), and two empty tables for later
(horse-feed-catalog.csv, horse-brand-picks.csv: brands are left out of this version).
Differences: hours of turnout are scored instead of riding, nutrition is scored without a calorie match, the overall label can't be better than
"Needs attention" when any area is under 50, and U1 says "Call an emergency vet now". Every card names its sources and a test fails if one is missing.
Version 1.2 (26 Dec 2026): Dr. Anil's reviews of v1.0 and v1.1 and the horse items from his options list are in the engine. No open questions.

## Rabbit, guinea pig, hamster and bird (engine/rabbit/, engine/guinea_pig/, engine/hamster/, engine/bird/, v0.1-draft)
Pick the animal at the start, or run `python3 -m engine --answers examples/bird/kiwi-answers.json --json` (output goes to output/rabbit/, output/guinea-pig/, output/hamster/ or output/bird/).
`python3 -m engine --rules --species rabbit` (or guinea-pig, hamster, bird) prints the rule table. Tests: tests/test_exotics.py.
Each animal has its own questions, urgency signs, points, rules, sections, data and reference library (RB, GP, HS and BD ids). engine/shared/core.py runs them and holds no clinical content. engine/shared/small.py holds the answer lists and the two cards that rabbits, guinea pigs and hamsters share.
Bird means cage birds (parrots, finches, canaries, doves), not chickens. United States. Guinea pig breeds are draft and unverified; the top weights of 14 rabbit breeds were checked against the ARBA list; hamster lifespans, weights, cage and wheel sizes list their source in hamster-kinds.csv; bird lifespans, weights and diet shares were checked against US sources on 26 and 30 Dec 2026 (each number lists its source in bird-species.csv; three weights are Dr. Anil's, with no US source found). No food or product brands yet.
As for horses, the overall label can't be better than "Needs attention" when any area is under 50. Every card names its sources and a test fails if one is missing.
Rabbits, guinea pigs and hamsters: reviewed by Dr. Anil on 29 December 2026; one document, Small Mammals v1.1. Birds: v1.1 reviewed by Dr. Anil on 30 December 2026; his changes are in Bird v1.2. All four use the signs, levels and questions from Dr. Anil's options document.

## Ferret, gerbil, rat, mouse and chinchilla (engine/ferret/, engine/gerbil/, engine/rat/, engine/mouse/, engine/chinchilla/, v0.1-draft)
Pick the animal at the start, or run `python3 -m engine --answers examples/ferret/bandit-answers.json --json` (output goes to output/ferret/, output/gerbil/, output/rat/, output/mouse/ or output/chinchilla/).
`python3 tools/make_samples.py` builds all 25 sample scorecards; add `--pdf` to also print them with Chrome or Edge. Tests: tests/test_small_mammals_2.py.
Logic document: Clinical Review Small Mammals 2 v1.0 (30 Dec 2026). **Not reviewed by a veterinarian yet**: every level, point and number is a proposal. Source ids: FR, GB, RT, MS and CH; the last two of each are Dr. Anil's small mammals list v2 and Spencera's own proposals.
engine/shared/pocket.py runs the five and holds no clinical numbers. To change something: levels and signs in urgency.py (U1, ROWS), points in rubric.py (POINTS), targets and ages in mapping.py, card text in rules.py, tables in scorecard.py. A line that ends in ^ in rules.py is our own wording.
tests/small_mammals_2_review.json is a copy of the signs, levels, points and cards in the document; a test fails when the engine and the document differ, so change both together.
"Not eating", "No droppings" and other levels follow Dr. Anil's options list v2 (30 Dec 2026), which differs from Small Mammals v1.1 for some hamster signs. He still has to choose.

## Fish (engine/fish/, v0.1-draft)
One engine for freshwater and saltwater fish. Pick Fish at the start, or run `python3 -m engine --answers examples/fish/ruby-answers.json --json` (output goes to output/fish/).
`python3 -m engine --rules --species fish` prints the rule table. Tests: tests/test_fish.py.

22 kinds that are common in US homes. Tank size, temperature and lifespan each list their source in fish-species.csv; green chromis and firefish have no US care source yet. Fish run on engine/shared/core.py.

Not reviewed by a veterinarian yet.

## Reptile (engine/reptile/, v0.2-draft, 30 Dec 2026)
One engine for snakes, lizards, and turtles and tortoises. Pick Reptile at the start, or run `python3 -m engine --answers examples/reptile/spike-answers.json --json` (output goes to output/reptile/).
`python3 -m engine --rules --species reptile` prints the rule table (RM, RN, RA, RB, RH). Tests: tests/test_reptile.py. Samples: Spike (bearded dragon), Noodle (ball python), Mitsu (corn snake), Shelly (slider), Pebble (Russian tortoise), Ziggy (emergency stop).

Questions follow the group. The owner picks the type (Snake / Lizard / Turtle or tortoise), then the kind from a numbered list (no typing; "Other ..." asks for the name). After that every question and option list is the group's own:
- Snakes: length in feet, prey type, live prey, prey size, how often and where it eats, a soaking-size water bowl, humid hide, shed (eye caps). No calcium, greens or shell questions.
- Lizards: insects (gut-loading, wild-caught bugs), greens, calcium and multivitamin, humid hide, shed (toes and tail), climbing for tree-dwellers; misting for chameleons.
- Water turtles: water gallons (10 per inch of shell), dry dock, water heater, filter, water changes, shell, beak. No shed, humidity or cool-end questions.
- Tortoises and box turtles: floor size of the pen (square feet, indoors or out), soaking dish, cuttlebone or calcium, shell (pyramiding, soft spots, shell rot), beak.
The worry list is also per group (snakes 20 signs, lizards 23, turtles 22): a snake never sees shell, jaw or leg signs; pyramiding only for land turtles; floating only for water turtles; egg signs never for males.

33 kinds in engine/reptile/data/reptile-species.csv. Snakes: ball python, corn or rat snake, kingsnake or milk snake, western hognose, garter snake, sand boa, boa constrictor. Lizards: bearded dragon, leopard, crested, gargoyle and
African fat-tailed gecko, blue-tongued skink, veiled and panther chameleon, green anole, uromastyx, Argentine tegu, savannah monitor, green iguana. Turtles and tortoises: red-eared or yellow-bellied slider, painted, map, musk or mud turtle,
box turtle, Russian, Hermann's, red-footed and sulcata tortoise. Each kind has a warm-spot range, cool-end minimum, humidity (or water temperature), UVB need, space, lifespan and size, and each number names its source (Merck husbandry table,
vet-reviewed PetMD and Chewy care sheets, Petco sheets developed with a vet, VCA, WSU). Gargoyle gecko and the "Other ..." kinds have no checked numbers, so heat and space are not judged for them.
Reference library: engine/reptile/data/reptile-reference-library.csv (RP01-RP41; RP30 = Spencera proposal). Cards that cover many kinds cite only the general sources plus the animal's own care sheets.

Salmonella advice follows the CDC. Find a reptile vet: arav.org. Points, bands and the values marked VALIDATE (temperature and humidity slack, enclosure-size conversions, adult ages, panther chameleon basking range) are Spencera proposals.
Not reviewed by a veterinarian yet.
