"""Small statistics helpers. (This file contains DELIBERATELY planted bugs.)"""


def mean(numbers: list[float]) -> float:
    """Arithmetic mean. Should raise ValueError on an empty list."""
    return sum(numbers) / len(numbers)


def median(numbers: list[float]) -> float:
    """Median. For an even number of elements, the mean of the two middle elements."""
    s = sorted(numbers)
    mid = len(s) // 2
    return s[mid]


def percent_change(old: float, new: float) -> float:
    """Percent change from old to new. ValueError if old == 0."""
    return (new - old) / old * 100
