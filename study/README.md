# Reluctant-yes study kit

> **DRAFT and STUB throughout.** Nothing in this folder recruits anyone, pays anyone, calls a model or publishes anything. Every chat, rating and planning input here is invented until a real step replaces it, and each one says STUB. The information sheet and the Prolific listing need an ethics review before anyone sees them.

This folder holds the working parts of Path H, the second paper's reader study, for tickets T-074 to T-091 in [the tickets](../TICKETS.md). The design is the [reluctant-yes set plan](../docs/new-set-sources.md). One reply, such as "oh i can do it i guess", is shown after a welcome history, a burden history and no history, and readers say separately whether the person agreed, how willing they sound and whether they sound irritated. A model does well only if its forecast moves when readers move. The kit lets the next person run the practice round's analysis, size the main round and show a board what readers would see, before a single real rating exists.

## What's here

| File | What it is | Status |
| --- | --- | --- |
| [consent.md](consent.md) | One-page information sheet for readers with an explicit agree step, plus notes for the review board | DRAFT, needs an ethics review |
| [prolific.md](prolific.md) | The study listing for the practice round and the main ratings, pay at Prolific's recommended rate and attention checks within its rules | DRAFT, not posted |
| [rating_form.html](rating_form.html) | A local page that walks through consent, two attention checks, five chats and the AI-use question. Open it in a browser from disk | DRAFT. Its chats are STUB and it saves and sends nothing |
| `ratings.py` | The ratings file format, the draft exclusion rules, the pilot's 20-point rule, gate H6's readers-moved check, split-half reliability and the agreed-but-reluctant share | Code, tested |
| `power.py` | The pilot rule's pass chance and the main round's precision and cost for 5 to 30 readers per version and 100 to 200 families | Code, tested. Its inputs are STUB until the pilot |
| `stub_ratings.py` | Invented ratings in the real format for both designs, to exercise the two modules above | STUB generator, tested |
| `test_*.py` | 58 checks, run with the rest of the repository's tests | |

## Run it

Run these from the repository root with Python 3.12, since the simulation uses `random.binomialvariate`.

The checks on an invented practice round, every line marked STUB. Add `--phase main` for the main round's size.

```sh
python3.12 -m study.stub_ratings
```

The planning tables from assumed inputs, in about 7 seconds.

```sh
python3.12 -m study.power
```

Write an invented practice file outside git, then redraw the planning tables from it and print its checks.

```sh
python3.12 -m study.stub_ratings --out ~/subtext-stub/STUB-pilot.json
python3.12 -m study.power --from ~/subtext-stub/STUB-pilot.json
python3.12 -m study.ratings ~/subtext-stub/STUB-pilot.json
```

The kit's tests alone. They also run with the rest of the repository's tests.

```sh
python3.12 -B -m unittest study.test_ratings study.test_power study.test_stub_ratings study.test_rating_form
```

Once the practice round has real ratings, an import from the survey tool writes them in the same format with `"stub": false`, kept outside git, and the `--from` and `study.ratings` commands run on that file unchanged.

## How a stub stays a stub

- Every invented id starts with `STUB-`, and every invented file says `"stub": true` and carries a notice saying it is not data.
- Every line printed from a stub, or from planning inputs nobody has measured, starts with `STUB`.
- `stub_ratings.py` writes only a stub, only to a new file whose name contains `STUB`, and refuses any place inside `results/` or `private-data/`, ignoring letter case.
- A ratings file has to say whether it is a stub, so a real import can't drop the mark by leaving the field out.
- The repository ignores `*.json` outside the reviewed results, so a stub file can't be committed by accident.
- The draft page shows a DRAFT banner and labels every chat "STUB chat, invented for this draft". Its chats share no run of six words with Circa, CEI or CSC. Its two shortest replies, "yeah ok" and "if i have to", appear in them whole, as everyday phrases do.

## STUB planning numbers, from assumed inputs

These come from `python3.12 -m study.power` with placeholder inputs. They assume 30% of readers hear reluctance after a welcome history, families differ in how far readers move by 15 points, and a model's move for one family strays from readers' by 10 points. The practice round replaces all but the last. They are planning numbers, not findings, and like the tool's own output each line below starts with STUB.

- **STUB planning number. The pilot rule is a coin flip at its own threshold.** The rule passes when the mean move over the hedged practice families is at least 20 points. If readers truly move 20 points it passes about 52% of the time, at 25 points about 79% and at 30 points about 95%. At 10 points it still passes about 7% of the time.
- **STUB planning number. The pilot's mean move is less certain than the plan says.** The plan puts it within about 8 points, averaging all 20 practice families at an even split. But the rule reads only the hedged families, 13 of 20 in the plan's mix, so readers' votes alone give about 9.5 points, and with families differing it is about 12.5.
- **STUB planning number. The main round as planned catches a 10-point shortfall but not reliably a 5-point one.** With 150 families and 15 readers per version, a model whose move falls 10 points short of readers' is caught nearly every time, and one falling 5 points short about 74% of the time. Reaching 80% for 5 points takes about 200 families at 15 readers (83%, about $2,190 on an ordinary account) or 150 families at 30 readers (89%, about $3,270). 150 at 20 readers reaches about 79%.
- **STUB planning number. The leaner plan loses the small gaps.** 100 families at 10 readers costs about $730 and catches a 10-point shortfall about 94% of the time, but a 5-point one only about 44%.
- **STUB planning number. Costs match the plan within $10.** The practice round is about $266 ordinary or $248 academic, and the main ratings about $1,635 or $1,526 with the 15% top-up.

## The tickets

| Ticket | What the kit gives | What still needs a person or money |
| --- | --- | --- |
| T-074 Search for consented messages | Nothing new. The source list is in the plan | The owner downloads the open sources and counts short replies outside git |
| T-075 Go and ceiling | The cost of each design above, from `power.py` | The owner's decision |
| T-076 Source route | Nothing | The owner's pick, with an explicit yes for elicited replies |
| T-077 Who reviews the ethics | Board notes in the information sheet | A university collaborator or a written quote from an external board |
| T-078 Protocol and consent | The reader sheet and the rating page | Writer, checker and reviewer sheets, a debrief and the full protocol |
| T-079 Privacy and providers | The data flow in the board notes, and a rating page that stores nothing | The provider list with retention terms, and a skeptic's review |
| T-080 Ethics approval | The sheet, listing and page as attachments | A board's decision |
| T-081 to T-083 Seeds, histories, checks | `assign_readers` deals any family list into balanced sessions | Paid writers and checkers, after approval |
| T-084 Practice round | The pilot listing, the 20-point rule in `ratings.py` and its pass chance in `power.py` | Real families and 45 paid readers |
| T-085 Sample size | `power.py --from` measures the inputs from the practice file and redraws every table | The smallest shortfall worth catching, an owner decision |
| T-086 Preregister | Analysis code tested on invented data, which the ticket asks for, and draft exclusion rules | Freezing the rules in the follow-up protocol before any main rating |
| T-087 Main ratings | The main listing and balanced sessions for 150 readers | 150 paid readers, after approval |
| T-088 Did readers move | The readers-moved check, split-half reliability and the agreed-but-reluctant share in `ratings.py` | Real ratings |
| T-089 Models forecast the set | Nothing yet. The runners and yardsticks for the public tests are the pattern to copy | Frozen settings and the consented provider list |
| T-090 Analysis and skeptic | The readers' side of the analysis | The model side and a skeptic's verdict on each claim |
| T-091 Second paper | Nothing | Everything after T-090 |

T-092 to T-094, the data statement, scheduled deletion and the blind review of next texts, are not covered.

## Decisions for the owner

1. **Go and ceiling (T-075).** The full build is about $4,100 to $4,400 in the plan, plus a board if no university collaborator reviews it.
2. **The pilot rule.** Keep "a mean move of at least 20 points", which passes a true 20-point move only half the time, or change it before the pilot to a rule such as "the interval's lower end above 10 points". Either way it goes into the follow-up protocol before the pilot runs.
3. **The smallest shortfall worth catching.** 10 points fits the planned 150 families at 15 readers. 5 points needs about 200 families or 30 readers per version.
4. **The draft exclusions.** Missing 2 of 3 obvious chats leaves a reader out, and so does saying yes to AI use. Unclear willingness votes count in the share's denominator, so the share is of all kept readers.
5. **Failing both attention checks.** Reject, or screen out with a partial reward. Prolific allows either.
6. **Who reads.** US and UK adults fluent in English is the plan's proposal. No minimum approval rate is set.
7. **Dates.** The withdrawal date, the date the Prolific IDs are deleted and the deletion date for private records.

## Checks run on 18 December 2026

- All 58 kit tests pass with the repository's other tests, through `python3.12 -B -m unittest`.
- Each module ran through its own entry point in a fresh process, both designs and the `--from` path included.
- The rating page ran end to end in a browser at phone width, with no console errors, no request beyond the page itself, nothing in browser storage and no sideways scroll.
- Prolific's pricing and attention check pages were read on 18 December 2026.
