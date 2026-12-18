# Reproducing the December 17 public analysis

The following terminal outputs were obtained with Python 3.12.16, the standard library and the two files identified in the [data card](data-card.md). They contain aggregate statistics only. Compare them with the five commands in the [quick start](../README.md). Distinguish deterministic baselines from provider runs. No provider was used.

## Circa coverage and expressions

`python3 -B public_circa.py "$HOME/Downloads/circa-data.tsv"`

```text
Circa reader agreement on indirect answers
Answer contains     Pairs    Votes   Unanimous   No majority   Peer Brier
All pairs           34268   171320       49.1%          8.0%       0.3559
i guess                12       60       16.7%         16.7%       0.6250
whatever               24      120       33.3%          8.3%       0.5000
maybe                  45      225       42.2%         17.8%       0.4639
None of these       34187   170915       49.2%          8.0%       0.3555
Cues may overlap. Peer Brier predicts each vote from the rest (lower is better).
Pairs with 4 votes: 20. With 5 votes: 34248.

Interpretation                       Votes  Strict pairs  Relaxed pairs
Yes                                  70213         14504          16628
No                                   51876         10829          12833
Probably yes / sometimes yes         12184          1244             --
Probably no                          11032          1160             --
Conditional yes                      13778          2583           2583
In the middle                         6958           638            949
Unsure                                2918            63             --
Other                                 2361           504            504
No majority                             --          2743            771
Disagreements with supplied gold out of 34268 pairs: strict 0, relaxed 0.

Situation            Pairs   Strict NA   i guess  whatever    maybe
Food preferences      3210         214         0         9        0
Weekend plans         3465         257         2         1        1
Reading               3445         293         2         4        2
New neighbors         3356         252         2         0        4
Coworkers             3452         243         2         0       18
Music                 3483         254         0         0        2
Visiting              3487         239         1         8        4
Old neighbors         3391         233         2         0        7
Buying a home         3500         384         0         2        4
Job change            3479         374         1         0        3

Whole-answer counts ignoring case and punctuation:
i guess                      0
whatever                     0
maybe                        0
oh i can do it i guess       0
oh whatever yeah             0
i guess (strict): Probably yes / sometimes yes 5, Yes 4, No majority 2, No 1
i guess (relaxed): Yes 11, No 1
whatever (strict): Yes 10, No 6, In the middle 2, No majority 2, Probably yes / sometimes yes 2, Other 1, Probably no 1
whatever (relaxed): Yes 13, No 7, In the middle 3, Other 1
```

## Question overlap and label reconstruction

`python3 -B circa_audit.py "$HOME/Downloads/circa-data.tsv"`

```text
{
  "sha256": "98454df6b716dd7ff5f83a3db298849f05414688e81c2ee21b8e5a548ed897aa",
  "rows": 34268,
  "panel_sizes": {
    "5": 34248,
    "4": 20
  },
  "votes": 171320,
  "other_votes": 2361,
  "other_rows": 830,
  "strict": {
    "majorities": {
      "Yes": 14504,
      "No": 10829,
      "In the middle": 638,
      "Probably yes / sometimes yes": 1244,
      "Probably no": 1160,
      "No majority": 2743,
      "Conditional yes": 2583,
      "Other": 504,
      "Unsure": 63
    },
    "mismatches": 0,
    "four_vote_labels": {
      "Other": 1,
      "Yes": 8,
      "No": 6,
      "Conditional yes": 2,
      "Probably yes / sometimes yes": 2,
      "No majority": 1
    },
    "five_vote_agreement": {
      "observed": 0.715306003270264,
      "kappa": 0.605984757073936
    },
    "eligible": 30958,
    "eligible_five_votes": 30940,
    "expected_overlap": {
      "train": 18574,
      "test": 6192,
      "question": {
        "fraction": 0.9985743734056242,
        "rows": 6183.172520127625
      },
      "full_input": {
        "fraction": 0.005994129842785757,
        "rows": 37.11565198652941
      }
    }
  },
  "relaxed": {
    "majorities": {
      "Yes": 16628,
      "No": 12833,
      "In the middle": 949,
      "No majority": 771,
      "Conditional yes": 2583,
      "Other": 504
    },
    "mismatches": 0,
    "four_vote_labels": {
      "Other": 1,
      "Yes": 11,
      "No": 6,
      "Conditional yes": 2
    },
    "five_vote_agreement": {
      "observed": 0.8525402943237561,
      "kappa": 0.7636397263851995
    },
    "eligible": 32993,
    "eligible_five_votes": 32974,
    "expected_overlap": {
      "train": 19795,
      "test": 6599,
      "question": {
        "fraction": 0.9987555563823255,
        "rows": 6590.787916566966
      },
      "full_input": {
        "fraction": 0.006144524690415628,
        "rows": 40.547718432052726
      }
    }
  },
  "repetitions": {
    "question": {
      "distinct": 3345,
      "shared_keys": 75,
      "shared_rows": 1609,
      "largest": 40
    },
    "answer": {
      "distinct": 30323,
      "shared_keys": 1041,
      "shared_rows": 3897,
      "largest": 59
    },
    "pair": {
      "distinct": 34071,
      "shared_keys": 22,
      "shared_rows": 45,
      "largest": 4
    },
    "families": 3431,
    "family_sizes": {
      "10": 3392,
      "9": 36,
      "8": 3
    },
    "inputs": 34094,
    "repeated_inputs": 163,
    "repeated_rows": 337,
    "identical_except_id_pairs": 81,
    "strict": {
      "conflicts": 30,
      "including_missing": 18
    },
    "relaxed": {
      "conflicts": 10,
      "including_missing": 5
    }
  },
  "blocking": {
    "clusters": {
      "distinct": 3241,
      "shared_keys": 89,
      "shared_rows": 2299,
      "largest": 120
    },
    "missing_canonical": 10,
    "shared_before": 2299,
    "folds": 10,
    "excluded": 3289,
    "minimum": 90,
    "maximum": 640,
    "answer_matches_after": 4350
  }
}
```

## Ten held-out settings

`python3 -B circa_baseline.py "$HOME/Downloads/circa-data.tsv"`

```text
Circa strict Brier loss (lower is better). Each fold averages reader votes.
 Fold Situation            Train  Blocked  Pairs   Votes      prior   question     answer       both
    1 Visiting             30292      489   3487   17434   0.707901   0.747664   0.582223   0.610296
    2 Food preferences     30738      320   3210   16046   0.742634   0.764894   0.598165   0.622392
    3 Buying a home        30508      260   3500   17498   0.727398   0.788827   0.724325   0.749916
    4 Weekend plans        30223      580   3465   17324   0.740932   0.774180   0.529895   0.545578
    5 Old neighbors        30417      460   3391   16954   0.682924   0.694019   0.588701   0.601482
    6 Reading              30733       90   3445   17223   0.755079   0.812843   0.562130   0.611202
    7 Job change           30689      100   3479   17392   0.727146   0.757253   0.717174   0.729452
    8 Music                30655      130   3483   17415   0.740643   0.792388   0.551419   0.580075
    9 Coworkers            30596      220   3452   17258   0.707253   0.751456   0.624536   0.647738
   10 New neighbors        30272      640   3356   16776   0.703634   0.720353   0.605232   0.613148
                                                 by_pair   0.723555   0.760633   0.608652   0.631445
                                                 by_vote   0.723556   0.760634   0.608644   0.631439
```

## Fixed 100-row exercise

`python3 -B circa_task.py "$HOME/Downloads/circa-data.tsv"`

```text
10 situations, 10 question families, 100 answers, 500 reader votes
Always yes Brier loss: 1.0640
Always no Brier loss: 1.4560
```

## Writer and observer comparison

`python3 -B public_csc.py "$HOME/Downloads/data_part2.csv"`

```text
SHA256 612f37785daf7968cfa7cb62302af51d22c2856bcce249477bd579bdfb8904d7
20464 ratings, 5116 responses, 512 evaluators, 72 context IDs
Sarcasm scores 1-6. High = 4-6. Opposite = at least 3 of 4 opposite the writer.
best_friend: 2560 responses | mean writer 2.520, evaluator 2.752
  High writer 786/2560 (30.7%), evaluator 3711/10240 (36.2%)
  Opposite 496 (19.4%), observers higher 260, lower 236, tied 445 (17.4%)
colleague: 2556 responses | mean writer 2.469, evaluator 2.650
  High writer 793/2556 (31.0%), evaluator 3521/10224 (34.4%)
  Opposite 384 (15.0%), observers higher 183, lower 201, tied 491 (19.2%)
Best friend minus colleague, pooled opposite: +4.35 percentage points
Best friend minus colleague, equal weight per shared unit
writer: 128/128 in both conditions
  Writer +0.051, evaluator +0.101, opposite +4.33 percentage points
context: 27/45 in both conditions
  Writer +0.122, evaluator +0.106, opposite +4.69 percentage points
Across both roles: 0 exact writer/context pairs, 9 exact context/reply pairs
```
