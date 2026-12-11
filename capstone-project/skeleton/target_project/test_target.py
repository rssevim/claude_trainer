import pytest

from target_project.stats import mean, median, percent_change
from target_project.text import slug, word_count


def test_mean_normal():
    assert mean([1, 2, 3]) == 2


def test_mean_empty():
    with pytest.raises(ValueError):
        mean([])


def test_median_odd():
    assert median([3, 1, 2]) == 2


def test_median_even():
    assert median([4, 1, 3, 2]) == 2.5


def test_percent_change():
    assert percent_change(50, 75) == 50


def test_percent_change_zero():
    with pytest.raises(ValueError):
        percent_change(0, 10)


def test_slug():
    assert slug("Hello Wörld!") == "hello-world"


def test_word_count():
    assert word_count("  one   two three ") == 3
