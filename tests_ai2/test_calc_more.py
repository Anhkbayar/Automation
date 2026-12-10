import pytest

import calc


@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (60.01, "D"),
        (70.01, "C"),
        (80.01, "B"),
        (90.01, "A"),
    ],
)
def test_letter_grade_just_above_lower_band_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


def test_gpa_averages_tuple_of_scores_to_a_fractional_value():
    assert calc.gpa((100, 89.99, 69.99)) == pytest.approx(8 / 3)


def test_scholarship_rejects_invalid_gpa_even_when_there_is_a_violation():
    with pytest.raises(ValueError):
        calc.scholarship(-0.01, 15, True)


def test_total_score_accepts_fractional_component_values():
    components = (2.5, 17.5, 6.25, 3.75, 21.5)

    result = calc.total_score(*components)

    assert result == pytest.approx(51.5)
    assert 0 <= result <= 100
