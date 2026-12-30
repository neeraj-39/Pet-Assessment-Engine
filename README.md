# Pet Assessment Engine

The health assessment behind the Spencera Pet Parent App. It asks the owner questions about their pet, scores the answers, and writes a Health Scorecard.
It uses fixed rules and works offline, without AI. The one exception is an optional web search for dog and cat food calories, which only runs if an API key is set.

**Draft: not clinically validated.** The scorecard is a care guide, not a diagnosis.

## Run it
You need Python 3.9 or later. There is nothing else to install (pytest is needed only for the tests). On Windows, type `python` instead of `python3`.

| To do this | Type this |
|---|---|
| Answer the questions yourself | `python3 -m engine` |
| Use a saved example | `python3 -m engine --answers examples/dog/milo-answers.json` |
| See the rules for an animal | `python3 -m engine --rules --species cat` |
| Run the tests | `python3 -m pytest -q tests` |
| Run the dog fairness checks | `python3 -m quality_engine` |
| Build sample scorecards (ferret, gerbil, rat, mouse, chinchilla) | `python3 tools/make_samples.py` |

Scorecards are saved in `output/`. Open the .html file in a browser; print it to get a PDF.

## Animals
| Animal | Review document | Dr. Anil's review included |
|---|---|---|
| Dog | Dog v2.2 | Yes |
| Cat | Cat v1.2 | Yes |
| Horse and pony | Horse v1.2 | Yes |
| Rabbit, guinea pig, hamster | Small Mammals v1.1 | Yes |
| Bird (cage birds) | Bird v1.2 | Yes |
| Fish (freshwater and saltwater) | Fish v1.0 | Not yet |
| Reptile (snakes, lizards, turtles and tortoises) | Reptile v1.0 | Not yet |
| Ferret, gerbil, rat, mouse, chinchilla | Not in this repository yet | Not yet |

## Folders
| Folder | What it holds |
|---|---|
| `engine/` | One folder for each animal, plus `shared/` for code that several animals use |
| `examples/` | Saved answers to try, one folder for each animal |
| `docs/clinical-review/` | The latest review document for each animal |
| `docs/reference/` | The first sample scorecard and the foal vaccine chart |
| `docs/changelog.md` | What changed and when, and notes for each animal |
| `tests/` | Automatic tests |
| `quality_engine/` | Checks that dogs are treated fairly by age, weight, breed and size |
| `tools/` | Helper scripts |

## Inside an animal's folder
| File | What it holds |
|---|---|
| `inputs.py` | The questions and answer options |
| `mapping.py` | Life stages, targets and body condition |
| `rubric.py` | Points and weights |
| `urgency.py` | Warning signs and how urgent each one is |
| `rules.py` | The recommendation cards |
| `scorecard.py` | The sections and tables of the scorecard |
| `report.py` | Puts the scorecard together |
| `data/` | Breeds or species, and the reference library with its sources |

`engine/intake.py` asks the questions and `engine/render.py` draws the scorecard for every animal.

## Changing a rule
1. Change the review document first, then the engine.
2. Run the tests.
3. Add a line to `docs/changelog.md`.

U1 to U5 are internal levels. Owners only see High, Medium or Low.
