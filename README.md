# Monte Carlo Simulation of Yahtzee Strategies

**Simulating 20,000 Yahtzee games per strategy to compare three decision rules, showing that a simple expected-value-style heuristic scores about 19 points more per game than a greedy rule.**

Course project for Georgia Tech ISYE 6644 (Simulation), Fall 2025.

![Distribution of total scores by strategy](assets/score_distribution_histogram.png)

## Problem

Yahtzee is a dice game of 13 turns, each with up to three rolls of five dice, where the player decides which dice to keep and which scoring category to use. Finding the optimal strategy exactly is a very large dynamic program, so this project uses Monte Carlo simulation to compare intuitive heuristic strategies instead.

## Method

A single-player game is simulated with five fair six-sided dice, 13 turns, and 13 scoring categories, each used once. Bonus Yahtzees are not modeled. Three strategies:

1. **Greedy immediate score.** Keeps all dice showing the most frequent face between rolls, then picks the remaining category with the highest immediate score.
2. **Frequency-based.** Same dice-keeping rule, but picks categories by priority: premium categories (Yahtzee, Large Straight, Small Straight, Full House), then the upper section, then Chance.
3. **EV-like heuristic.** Keeps made hands (Yahtzee, straights), tries to build straights from runs of four or more, otherwise keeps the most frequent face. Uses the same priority-based category choice as strategy 2.

Each strategy plays 20,000 games. The script reports the mean score, standard deviation, 95% confidence interval for the mean, and the probability of at least one Yahtzee in a game.

## Key results

Results from running `yahtzee_simulation.py` (20,000 games per strategy, seed 123):

| Strategy | Mean score | SD | 95% CI for mean | P(at least one Yahtzee) |
| --- | --- | --- | --- | --- |
| Greedy immediate score | 144.32 | 32.70 | [143.87, 144.77] | 0.454 |
| Frequency-based | 136.47 | 35.91 | [135.97, 136.97] | 0.456 |
| EV-like heuristic | 163.32 | 39.47 | [162.77, 163.87] | 0.434 |

The EV-like heuristic averages about 19 points more than the greedy strategy. The frequency-based strategy averages about 8 points less than greedy.

Numbers differ from the original course report due to deterministic tie-breaking.

![Total score by strategy, boxplots](assets/score_boxplot.png)

The histogram and boxplot are produced by the script's plot section, which simulates 1,000 games per strategy.

## Tech stack

Python (standard library: random, math, statistics, collections), Matplotlib

## How to run

```bash
python yahtzee_simulation.py
```

Python 3.8 or later. Matplotlib is only needed for the plot section. The number of games is `NUM_GAMES` in `main()` (20,000 by default).
