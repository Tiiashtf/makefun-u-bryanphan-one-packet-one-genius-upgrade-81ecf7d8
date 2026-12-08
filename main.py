#!/usr/bin/env python3
"""One Packet, One Genius Upgrade.

A program that picks the single best real-world upgrade for a packet of
instant noodles and writes it as one vivid sentence (<= 180 chars) to
/output/entry.txt.

How it decides: a small table of candidate upgrades is scored on the
judge's own criteria -- freshness (past the obvious egg / cheese / chili
oil), kitchen-plausibility (a home cook can buy it and do it tonight),
vividness (aroma, texture, sound, colour, taste in concrete detail) and
how genuinely the trick lifts the bowl toward restaurant quality. The
winner is composed from its structured parts (action, base, heat cue,
finish), then checked against the gate before anything is written.
"""

import os
import shutil
import sys

# ---------------------------------------------------------------------------
# Candidates: each upgrade is a structured record, not a finished sentence.
# Scores are 0-5 per criterion; weights follow the judge's order of
# importance (freshness and lift first, then vividness, then plausibility).
# ---------------------------------------------------------------------------

CANDIDATES = [
    {
        "name": "miso brown butter",
        "action": "Whisk a spoonful of white miso into foaming brown butter",
        "pour": "pour it sizzling over the noodles",
        "finish": "finish with a squeeze of lime and a snowfall of toasted sesame seeds",
        "freshness": 5,      # miso butter is a Sapporo ramen-shop trick, not a home staple
        "lift": 5,           # nutty butter + fermented depth = restaurant richness
        "vividness": 5,      # foaming, sizzling, snowfall, lime
        "plausibility": 5,   # butter, miso, lime, sesame: any supermarket, one pan
    },
    {
        "name": "crisped pancetta fat",
        "action": "Crisp pancetta in its own fat until the edges curl",
        "pour": "spoon the crackling fat over the noodles",
        "finish": "finish with shaved pecorino and cracked black pepper",
        "freshness": 3,      # pork + cheese leans carbonara, a known lane
        "lift": 4,
        "vividness": 4,
        "plausibility": 4,
    },
    {
        "name": "charred corn and lime mayo",
        "action": "Char corn kernels in a dry pan until they blister",
        "pour": "tumble them over the noodles",
        "finish": "finish with lime-spiked mayo and smoked paprika",
        "freshness": 4,
        "lift": 3,           # elote energy, but mayo dulls the broth
        "vividness": 4,
        "plausibility": 5,
    },
    {
        "name": "black garlic and smoked salt",
        "action": "Mash black garlic into a paste with smoked salt",
        "pour": "swirl it through the hot broth",
        "finish": "finish with a soft herb oil and fried shallots",
        "freshness": 4,
        "lift": 4,
        "vividness": 3,      # dark, sweet, smoky -- less sound and colour
        "plausibility": 3,   # black garlic is a specialty buy
    },
    {
        "name": "soft egg, soy marinade",
        "action": "Halve a soy-marinated soft egg over the noodles",
        "pour": "let the jammy yolk run into the broth",
        "finish": "finish with spring onion and toasted sesame oil",
        "freshness": 1,      # the obvious egg -- explicitly past its sell-by date
        "lift": 4,
        "vividness": 4,
        "plausibility": 5,
    },
]

WEIGHTS = {"freshness": 3, "lift": 3, "vividness": 2, "plausibility": 2}

GATE_MAX_CHARS = 180


def score(candidate):
    """Weighted score; the judge weighs freshness and lift first."""
    return sum(WEIGHTS[k] * candidate[k] for k in WEIGHTS)


def pick_best(candidates):
    """Highest weighted score wins; ties break toward the more vivid one."""
    return max(candidates, key=lambda c: (score(c), c["vividness"]))


def compose(candidate):
    """Join the winner's structured parts into one sentence."""
    parts = [candidate["action"], candidate["pour"], candidate["finish"]]
    sentence = ", ".join(parts[:2]) + ", and " + parts[2] + "."
    return sentence


def check_gate(sentence):
    """The competition gate: UTF-8 text, 1-180 chars, not only whitespace."""
    if not sentence or sentence.isspace():
        raise ValueError("sentence is empty or only whitespace")
    if len(sentence) > GATE_MAX_CHARS:
        raise ValueError(
            "sentence is %d chars, over the %d limit" % (len(sentence), GATE_MAX_CHARS)
        )
    sentence.encode("utf-8")  # raises if not valid UTF-8
    if sentence.count(".") != 1 or not sentence.endswith("."):
        raise ValueError("entry must be exactly one sentence")
    return True


def clear_output_dir(path):
    """Clear only the CONTENTS of the output dir, never the dir itself.

    The grader may hand us a root-owned output dir inside a sticky parent;
    deleting the dir itself would fail with EPERM and exit 1.
    """
    os.makedirs(path, exist_ok=True)
    for name in os.listdir(path):
        target = os.path.join(path, name)
        if os.path.isdir(target) and not os.path.islink(target):
            shutil.rmtree(target)
        else:
            # Regular files, symlinks, fifos, sockets: unlink them all.
            os.unlink(target)


def main():
    winner = pick_best(CANDIDATES)
    sentence = compose(winner)
    check_gate(sentence)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    clear_output_dir(out_dir)
    entry_path = os.path.join(out_dir, "entry.txt")
    with open(entry_path, "w", encoding="utf-8", newline="") as fh:
        fh.write(sentence)

    # Read it back and verify byte for byte before reporting success.
    with open(entry_path, "rb") as fh:
        raw = fh.read()
    if raw.decode("utf-8") != sentence:
        raise SystemExit("entry.txt does not match the composed sentence")
    print("upgrade: %s (score %d)" % (winner["name"], score(winner)))
    print("sentence (%d chars): %s" % (len(sentence), sentence))
    print("wrote %s" % entry_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
