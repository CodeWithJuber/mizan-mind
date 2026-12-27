"""Exact and small-sample statistics for paired pass/fail results. Standard library only."""
from math import comb, sqrt
from statistics import NormalDist

Z95 = NormalDist().inv_cdf(0.975)


def _counts(*values):
    if any(type(v) is not int or v < 0 for v in values):
        raise ValueError("counts must be nonnegative integers")


def wilson(passed, total, z=Z95):
    """Wilson score interval for one proportion. None when nothing was observed."""
    _counts(passed, total)
    if passed > total:
        raise ValueError("more passes than trials")
    if not total:
        return None
    rate = passed / total
    center = rate + z * z / (2 * total)
    margin = z * sqrt(rate * (1 - rate) / total + z * z / (4 * total * total))
    scale = 1 + z * z / total
    # The end points at 0 and 1 are exact; floating point would leave a residue there.
    return [(center - margin) / scale if passed else 0.0,
            (center + margin) / scale if passed < total else 1.0]


def mcnemar(gains, losses):
    """Exact two-sided McNemar p. Ties carry no information about direction."""
    _counts(gains, losses)
    changed = gains + losses
    tail = sum(comb(changed, i) for i in range(min(gains, losses) + 1))
    return min(1.0, 2 * tail / 2 ** changed)


def difference(gains, losses, total, z=Z95):
    """Paired difference in pass rate with an adjusted Wald interval.

    The interval adds one half to each cell of the paired 2x2 table (Agresti and Min, 2005),
    so it keeps a width when no pair changed. The estimate itself is not adjusted.
    """
    _counts(gains, losses, total)
    if gains + losses > total:
        raise ValueError("more changed pairs than pairs")
    if not total:
        return {"estimate": None, "ci95": None}
    size = total + 2
    center = (gains - losses) / size
    error = z * sqrt(gains + losses + 1 - (gains - losses) ** 2 / size) / size
    return {"estimate": (gains - losses) / total,
            "ci95": [max(-1.0, center - error), min(1.0, center + error)]}


def holm(pvalues):
    """Holm step-down adjusted p-values, in the order given."""
    if any(not 0 <= p <= 1 for p in pvalues):
        raise ValueError("p-values must lie between 0 and 1")
    adjusted, highest = [0.0] * len(pvalues), 0.0
    for rank, index in enumerate(sorted(range(len(pvalues)), key=pvalues.__getitem__)):
        highest = max(highest, min(1.0, (len(pvalues) - rank) * pvalues[index]))
        adjusted[index] = highest
    return adjusted


def agreement(pairs):
    """Percent agreement and Cohen's kappa for two reviewers' yes/no labels."""
    pairs = list(pairs)
    if not pairs:
        return {"labels": 0, "agreed": 0, "percent": None, "kappa": None}
    total = len(pairs)
    agreed = sum(a == b for a, b in pairs)
    first, second = sum(a for a, _ in pairs), sum(b for _, b in pairs)
    # Chance agreement kept in integers, so "every label identical" is detected exactly.
    chance = first * second + (total - first) * (total - second)
    kappa = None if chance == total ** 2 else (agreed * total - chance) / (total ** 2 - chance)
    return {"labels": total, "agreed": agreed, "percent": 100 * agreed / total, "kappa": kappa}
