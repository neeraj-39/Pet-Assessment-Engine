# Dog fairness report

Run on 23 Dec 2026. 7,560 comparisons: 6,329 OK, 478 too little change, 617 too much change, 136 wrong.

One cause can fail for every breed, so look at the list below, not at the totals.

## What is fine

- Emergencies: all 871 tests stopped the assessment, at every age, breed and size.
- Warning signs: never softer for an old dog (198 comparisons).
- Weight: calories go up smoothly with weight (285 comparisons).
- Weight alone does not change the score (413 comparisons).
- Body condition changes only nutrition, and in the right direction (592 comparisons).
- Age alone never moves the score by more than the limit without a stated reason (208 comparisons).
- Breed file: ages and weights are in a sensible order for all 120 breeds.
- Safety: Milo is still 71/100, and the engine files were not changed.

## What is unfair: the worst 10 cases

| # | Problem | Worst case | Numbers | Found in |
|---|---|---|---|---|
| 1 | **Old dogs get exercise advice that contradicts itself.** The report says to keep walks shorter, and also to do more, jog or follow a long day. | Ayden (has arthritis) | exercise advice: keep walks shorter -> add 40 minutes a day; jog for 15 minutes; do agility; take a longer weekend outing; follow a 70-minute day | 100 breeds |
| 2 | **Overweight dogs are told to feed more.** The report asks the owner to slim the dog down and to increase the food. It may be right (too little food is also a risk), but it reads as a contradiction. Dr. Anil should decide. | Ayden | feeding advice: overweight, eats 710 kcal -> told to increase to 930 kcal | 8 breeds |
| 3 | **Puppies are scored against the adult activity target.** A young puppy loses points for not doing an adult's exercise. | Mastiff: 3 months vs 3y | activity target (min): 60 -> 60; told to add 25 minutes a day; activity score 65 | 100 breeds |
| 4 | **Calories and food advice jump at an age limit.** Same dog, same weight, same food, one month older: the target drops, the report says it is overfed and takes points off. | Mastiff 175 lb: 1y 11m vs 2y (growth ends) | same food amount: accepted -> marked as too much, 8 nutrition points off; target 3,720 to 2,610 kcal (-30%); score 77 to 75 | 120 breeds |
| 5 | **Small dogs are scored like giant dogs.** The activity target follows the breed group, not the dog's size. | Norfolk Terrier (11.5 lb) vs Great Dane (142.4 lb) | activity target (min): 60 -> 60; with the same answers it scores 77, a Chihuahua 81; activity 65 vs 85 | 15 breeds |
| 6 | **The activity target never changes with age.** A dog past its usual lifespan has the same target as at 3 years. | Ayden: 3y vs 13y 6m | activity target (min): 60 -> 60; loses 30 activity points | 120 breeds |
| 7 | **The healthy peer never changes.** The report says 'a healthy 13-year-old', but the number is the same at every age. | Ayden: 3y vs 13y 6m | healthy peer: 87 -> 87; report label: '13-year-old German Shepherd Dog' | 120 breeds |
| 8 | **The report never says the dog is past its usual lifespan.** The owner is not told that this age is already good going for the breed. | Ayden: 3y vs 13y 6m | report mentions usual lifespan: - -> no | 120 breeds |
| 9 | **Two breed files give different lifespans.** The same breed has two answers, so a lifespan line could show the wrong one. | Bloodhound | usual lifespan (years): 10-12 (Dr. Anil) -> 7-10 (dog-breeds.csv) | 18 breeds |
| 10 | **The score changes with no stated reason.** More than 2 points. | Old big vs young small: German Shepherd 13y 70 lb vs Chihuahua 2y 6 lb | overall score: 76 -> 81; exam overdue +1.25 (fair); activity target +4 | 2 tests |

## Ayden (German Shepherd, 13 years 6 months)

He scores 65, a healthy peer 87. His most urgent finding is U3.

- About 15 of the points he loses come from his care answers, not his age: body condition 4, heartworm 3, brushing, nails, ears 2.7, vaccines 2.5, food amount 2, fleas and ticks 1.25. Age should not hide these. (The food amount points are case 2 above.)
- About 6 points come from the 60-minute activity target. This is the only part of his score that age could fairly change.

## Fixes compared (nothing applied)

The minutes and the peer change are test values, not proposals. Real ones need a US source and Dr. Anil's approval.

| Fix | Ayden's score | Peer | Gap | What it does |
|---|---|---|---|---|
| Now | 65 | 87 | 22 | - |
| (a) Activity target 45 min | 66 | 87 | 21 | Activity 55 to 58 |
| (a) Activity target 30 min | 68 | 87 | 19 | Activity 55 to 69 |
| (a) Activity target 20 min | 71 | 87 | 16 | Activity 55 to 85 |
| (b1) Peer 5 points lower, inside the engine | 60 | 82 | 22 | **Unfair:** his own score falls too, because each area starts at the peer score |
| (b2) Peer 5 points lower, only where it is shown | 65 | 82 | 17 | Smaller gap, same score |
| (c) Add the line "13 is past the usual 7-10 years for this breed" | 65 | 87 | 22 | Tells the owner his age is unusual; score and urgency stay |

**Suggested order**

1. (c) first. It uses lifespans we already have from Dr. Anil. Read them from dog-breed-ages.csv only, because the other file disagrees for some breeds.
2. Remove the clashing exercise advice for old dogs. No new medical number is needed.
3. (a) next, once Dr. Anil approves the minutes by age.
4. (b) last. We have no source for a peer score by age and breed. Until then, call it "healthy dog reference", not "healthy 13-year-old".

## Questions for Dr. Anil

1. How many minutes a day for an old dog, a puppy, and a small dog in an active breed group (for example a Jack Russell)?
   Starting point, not approved: [PetMD](https://www.petmd.com/dog/wellness/evr_dg_exercise_for_your_senior_dog) (US, written by a vet) says 30 to 60 minutes a day for senior dogs, and that a 20-minute walk can be enough for one with mobility problems.
2. Should calories step down over a few weeks when growth ends or a dog becomes a senior, instead of on one day?
3. If an overweight dog already eats less than the weight-loss target, should the report say "increase the food" or "ask your vet"?

## How results are marked

- Score: more than 2 points with no stated reason is "too much". Calories: more than 20% in one month is "too much". These are testing limits, not medical numbers.
- Activity target and peer: only the direction is checked, because there are no approved numbers yet.
- Test dogs use Milo's answers with an ideal body condition, the breed's average weight from Dr. Anil's file, and food matched to the dog.
