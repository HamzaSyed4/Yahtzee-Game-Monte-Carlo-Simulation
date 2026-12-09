import random
import math
import statistics
from collections import Counter
import matplotlib.pyplot as plt



# 1. Basic game / scoring setup


CATEGORIES = [
    "ONES", "TWOS", "THREES", "FOURS", "FIVES", "SIXES",
    "THREE_KIND", "FOUR_KIND", "FULL_HOUSE",
    "SMALL_STRAIGHT", "LARGE_STRAIGHT",
    "YAHTZEE", "CHANCE"
]

PREMIUM_CATS = ["YAHTZEE", "LARGE_STRAIGHT", "FULL_HOUSE", "SMALL_STRAIGHT"]


def roll_dice(k: int) -> list[int]:
    """Roll k fair six-sided dice."""
    return [random.randint(1, 6) for _ in range(k)]


def score_upper(dice: list[int], face: int) -> int:
    """Score for upper-section category (face 1-6)."""
    return sum(d for d in dice if d == face)


def is_n_of_a_kind(counts: Counter, n: int) -> bool:
    """Check if there is n-of-a-kind in the hand."""
    return any(c >= n for c in counts.values())


def is_full_house(counts: Counter) -> bool:
    """Full house: 3 of one face, 2 of another (Yahtzee also counts here for simplicity)."""
    vals = sorted(counts.values())
    return vals == [2, 3] or vals == [5]


def is_small_straight(dice: list[int]) -> bool:
    """Small straight: any 4-long sequence."""
    s = set(dice)
    for seq in ({1, 2, 3, 4}, {2, 3, 4, 5}, {3, 4, 5, 6}):
        if seq.issubset(s):
            return True
    return False


def is_large_straight(dice: list[int]) -> bool:
    """Large straight: 1-2-3-4-5 or 2-3-4-5-6."""
    s = set(dice)
    return s == {1, 2, 3, 4, 5} or s == {2, 3, 4, 5, 6}


def score_hand(dice: list[int]) -> dict[str, int]:
    """
    Return a dict mapping each category to the score for this hand.
    Upper section: sum of given face.
    Lower section: standard Yahtzee scoring.
    """
    dice = sorted(dice)
    counts = Counter(dice)
    scores: dict[str, int] = {}

    # Upper section
    scores["ONES"] = score_upper(dice, 1)
    scores["TWOS"] = score_upper(dice, 2)
    scores["THREES"] = score_upper(dice, 3)
    scores["FOURS"] = score_upper(dice, 4)
    scores["FIVES"] = score_upper(dice, 5)
    scores["SIXES"] = score_upper(dice, 6)

    total = sum(dice)

    # Lower section
    scores["THREE_KIND"] = total if is_n_of_a_kind(counts, 3) else 0
    scores["FOUR_KIND"] = total if is_n_of_a_kind(counts, 4) else 0
    scores["FULL_HOUSE"] = 25 if is_full_house(counts) else 0
    scores["SMALL_STRAIGHT"] = 30 if is_small_straight(dice) else 0
    scores["LARGE_STRAIGHT"] = 40 if is_large_straight(dice) else 0
    scores["YAHTZEE"] = 50 if is_n_of_a_kind(counts, 5) else 0
    scores["CHANCE"] = total

    return scores



# 2. Helper functions for strategies


def most_frequent_value(dice: list[int]) -> int:
    """Return the die face that appears most often (break ties in favor of larger face)."""
    counts = Counter(dice)
    max_count = max(counts.values())
    candidates = [v for v, c in counts.items() if c == max_count]
    return max(candidates)


def choose_keep_indices_frequency(dice: list[int]) -> list[bool]:
    """
    Simple policy: keep all dice showing the most frequent face,
    re-roll everything else.
    """
    target = most_frequent_value(dice)
    return [d == target for d in dice]


def choose_category_greedy(dice: list[int], remaining_categories: set[str]) -> tuple[str, int]:
    """
    Greedy category choice: among remaining categories, pick the one that
    gives the highest immediate score for this hand.
    """
    scores = score_hand(dice)
    best_cat = None
    best_score = -1

    for cat in CATEGORIES:
        if cat not in remaining_categories:
            continue
        sc = scores[cat]

        if sc > best_score or (
            sc == best_score and best_cat is not None
            and CATEGORIES.index(cat) > CATEGORIES.index(best_cat)
        ):
            best_cat = cat
            best_score = sc

    return best_cat, scores[best_cat]


def choose_category_priority(dice: list[int], remaining_categories: set[str]) -> tuple[str, int]:
    """
    Priority-based category assignment:
      1) If a "premium" category (Yahtzee, Large/Straight, Full House)
         is available and scores > 0, take the highest scoring such category.
      2) Otherwise, use the best upper-section category with positive score.
      3) Otherwise, use CHANCE if available.
      4) Otherwise, fall back to greedy best among remaining.
    """
    scores = score_hand(dice)

    # 1) Premium categories
    best_cat = None
    best_score = -1
    for cat in PREMIUM_CATS:
        if cat in remaining_categories and scores[cat] > 0:
            if scores[cat] > best_score:
                best_cat = cat
                best_score = scores[cat]
    if best_cat is not None:
        return best_cat, scores[best_cat]

    # 2) Upper section (prefer higher faces)
    upper_order = ["SIXES", "FIVES", "FOURS", "THREES", "TWOS", "ONES"]
    best_cat = None
    best_score = -1
    for cat in upper_order:
        if cat in remaining_categories and scores[cat] > 0:
            if scores[cat] > best_score:
                best_cat = cat
                best_score = scores[cat]
    if best_cat is not None:
        return best_cat, scores[best_cat]

    # 3) Chance
    if "CHANCE" in remaining_categories:
        return "CHANCE", scores["CHANCE"]

    # 4) Fallback: greedy among remaining (iterate categories in a fixed order
    #    so ties are broken deterministically)
    best_cat = None
    best_score = -1
    for cat in CATEGORIES:
        if cat in remaining_categories and scores[cat] > best_score:
            best_cat = cat
            best_score = scores[cat]
    return best_cat, scores[best_cat]


def longest_consecutive_run(dice: list[int]) -> set[int]:
    #Return the set of values forming the longest consecutive run (e.g., {2,3,4,5} for a 2-3-4-5-6 hand).
    
    s = sorted(set(dice))
    if not s:
        return set()

    best_run: list[int] = []
    current: list[int] = [s[0]]

    for prev, cur in zip(s, s[1:]):
        if cur == prev + 1:
            current.append(cur)
        else:
            if len(current) > len(best_run):
                best_run = current[:]
            current = [cur]

    if len(current) > len(best_run):
        best_run = current[:]

    return set(best_run)


def choose_keep_indices_ev(dice: list[int], rolls_left: int) -> list[bool]:
    
    scores = score_hand(dice)

    # Strong made hand: keep everything
    if scores["YAHTZEE"] or scores["LARGE_STRAIGHT"] or scores["SMALL_STRAIGHT"]:
        return [True] * len(dice)

    # Try to build straights if we have a decent run and still have rolls
    run = longest_consecutive_run(dice)
    if len(run) >= 4 and rolls_left >= 1:
        return [d in run for d in dice]

    # Otherwise chase multiples
    return choose_keep_indices_frequency(dice)



# 3. Simulating a full game


def simulate_game(strategy_name: str, rng: random.Random | None = None) -> tuple[int, bool]:
    """
    Simulate a full 13-turn Yahtzee game under a given strategy.
    Returns (total_score, yahtzee_happened_bool).
    """
    if rng is None:
        rng = random

    remaining: set[str] = set(CATEGORIES)
    total_score = 0
    yahtzee_happened = False

    for _turn in range(13):
        # First roll: all dice
        dice = [rng.randint(1, 6) for _ in range(5)]
        rolls_left = 2  

        # Decide which dice to keep between rolls
        while rolls_left > 0:
            if strategy_name in ("S1_GREEDY", "S2_FREQ"):
                keep_flags = choose_keep_indices_frequency(dice)
            elif strategy_name == "S3_EV":
                keep_flags = choose_keep_indices_ev(dice, rolls_left)
            else:
                raise ValueError(f"Unknown strategy: {strategy_name}")

            # Re-roll unkept dice
            new_dice: list[int] = []
            for keep_flag, value in zip(keep_flags, dice):
                if keep_flag:
                    new_dice.append(value)
                else:
                    new_dice.append(rng.randint(1, 6))
            dice = new_dice
            rolls_left -= 1

        # End of turn: choose category
        scores = score_hand(dice)
        if scores["YAHTZEE"] > 0:
            yahtzee_happened = True

        if strategy_name == "S1_GREEDY":
            cat, sc = choose_category_greedy(dice, remaining)
        elif strategy_name in ("S2_FREQ", "S3_EV"):
            cat, sc = choose_category_priority(dice, remaining)
        else:
            raise ValueError(f"Unknown strategy: {strategy_name}")

        remaining.remove(cat)
        total_score += sc

    return total_score, yahtzee_happened


# 4. Experiment wrapper

def run_experiment(num_games: int = 5000, seed: int = 0) -> dict[str, dict]:
    """
    Run num_games games per strategy and return summary statistics:
      - mean
      - standard deviation
      - 95% CI for the mean
      - P(at least one Yahtzee) + CI
    """
    rng = random.Random(seed)

    strategies = {
        "S1_GREEDY": "Greedy immediate score",
        "S2_FREQ": "Frequency-based",
        "S3_EV": "EV-like heuristic",
    }

    results: dict[str, dict] = {}

    for key in strategies:
        totals: list[int] = []
        yahts = 0

        for _ in range(num_games):
            total, ya = simulate_game(key, rng=rng)
            totals.append(total)
            if ya:
                yahts += 1

        mean = statistics.mean(totals)
        s = statistics.stdev(totals)
        ci_half = 1.96 * s / math.sqrt(num_games)

        p_ya = yahts / num_games
        p_se = math.sqrt(p_ya * (1 - p_ya) / num_games)
        p_ci_half = 1.96 * p_se

        results[key] = dict(
            label=strategies[key],
            mean=mean,
            sd=s,
            ci=(mean - ci_half, mean + ci_half),
            p_ya=p_ya,
            p_ci=(p_ya - p_ci_half, p_ya + p_ci_half),
        )

    return results


def collect_totals(num_games: int = 1000, seed: int = 0) -> dict[str, list[int]]:
    """
    Simulate num_games games per strategy and return the list of total
    scores for each strategy (used for the histogram and boxplot).
    """
    rng = random.Random(seed)

    totals: dict[str, list[int]] = {}
    for key in ("S1_GREEDY", "S2_FREQ", "S3_EV"):
        totals[key] = [simulate_game(key, rng=rng)[0] for _ in range(num_games)]

    return totals


def main():
   
    NUM_GAMES = 20000   
    SEED = 123

    print(f"Simulating {NUM_GAMES} games per strategy (seed={SEED})...\n")
    res = run_experiment(NUM_GAMES, seed=SEED)

    print(f"{'Strategy':25s} {'Mean':>8s} {'SD':>8s} {'CI_low':>10s} "
          f"{'CI_high':>10s} {'P(Yahtzee)':>12s}")
    for key, info in res.items():
        m = info["mean"]
        sd = info["sd"]
        lo, hi = info["ci"]
        p = info["p_ya"]
        print(f"{info['label']:25s} "
              f"{m:8.2f} {sd:8.2f} {lo:10.2f} {hi:10.2f} {p:12.3f}")


# For Plots
    PLOT_GAMES = 1000
    print(f"\nCollecting {PLOT_GAMES} games per strategy for plots...\n")
    totals = collect_totals(num_games=PLOT_GAMES, seed=SEED)

    # Histogram
    plt.figure()
    plt.hist(totals["S1_GREEDY"], bins=40, alpha=0.5, label="Greedy")
    plt.hist(totals["S2_FREQ"], bins=40, alpha=0.5, label="Frequency")
    plt.hist(totals["S3_EV"], bins=40, alpha=0.5, label="EV-like")
    plt.xlabel("Total score")
    plt.ylabel("Frequency")
    plt.title("Distribution of total scores by strategy")
    plt.legend()
    plt.tight_layout()
    plt.show()  

    # Boxplot
    plt.figure()
    data = [
        totals["S1_GREEDY"],
        totals["S2_FREQ"],
        totals["S3_EV"],
    ]
    plt.boxplot(data, tick_labels=["Greedy", "Frequency", "EV-like"])
    plt.ylabel("Total score")
    plt.title("Total score by strategy")
    plt.tight_layout()
    plt.show() 

if __name__ == "__main__":
    main()

