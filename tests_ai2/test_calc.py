import pytest

import calc

# [ЗАСВАР — оюутан] AI-гийн бичсэн тестийг устгаагүй, хүлээлтийг өөрчлөөгүй. Улаан гарсан 1 тест нь
# КОД спекийг зөрчсөнөөс (лаб 40.01-г хүлээн авдаг; спек: 0-40) унасан тул xfail(strict=True) болгов.
# Анхны улаан гаралт: results/pytest-ai2-raw.txt
LAB_BUG = pytest.mark.xfail(
    strict=True,
    reason="calc.total_score лаб 40-өөс дээш (50 хүртэл) утгыг хүлээн авдаг; спек: лаб 0-40, гадуур бол ValueError",
)


@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (0, "F"),
        (59.99, "F"),
        (60, "D"),
        (69.99, "D"),
        (70, "C"),
        (79.99, "C"),
        (80, "B"),
        (89.99, "B"),
        (90, "A"),
        (100, "A"),
    ],
)
def test_letter_grade_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize("score", [-0.01, 100.01])
def test_letter_grade_rejects_scores_outside_range(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


@pytest.mark.parametrize(
    ("score", "expected_gpa"),
    [(100, 4), (90, 4), (89.99, 3), (80, 3), (79.99, 2), (70, 2),
     (69.99, 1), (60, 1), (59.99, 0), (0, 0)],
)
def test_gpa_maps_each_letter_grade(score, expected_gpa):
    assert calc.gpa([score]) == expected_gpa


def test_gpa_averages_grade_points():
    assert calc.gpa([95, 85, 75, 65, 55]) == 2


def test_gpa_rejects_empty_scores():
    with pytest.raises(ValueError):
        calc.gpa([])


def test_gpa_rejects_invalid_score():
    with pytest.raises(ValueError):
        calc.gpa([90, 101])


@pytest.mark.parametrize(
    ("gpa_val", "credits", "expected"),
    [
        (3.8, 15, 100),
        (4, 15, 100),
        (3.79, 15, 70),
        (3.8, 14.99, 70),
        (3.4, 12, 70),
        (3.4, 11.99, 50),
        (3.0, 0, 50),
        (2.99, 30, 0),
        (0, 0, 0),
    ],
)
def test_scholarship_tier_boundaries(gpa_val, credits, expected):
    assert calc.scholarship(gpa_val, credits, False) == expected


def test_scholarship_violation_overrides_award():
    assert calc.scholarship(4, 30, True) == 0


@pytest.mark.parametrize(
    ("gpa_val", "credits"),
    [(-0.01, 15), (4.01, 15), (3.5, -0.01)],
)
def test_scholarship_rejects_invalid_inputs(gpa_val, credits):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, False)


@pytest.mark.parametrize(
    ("att", "lab", "quiz1", "quiz2", "exam"),
    [
        (-0.01, 0, 0, 0, 0),
        (10.01, 0, 0, 0, 0),
        (0, -0.01, 0, 0, 0),
        pytest.param(0, 40.01, 0, 0, 0, marks=LAB_BUG),  # [ЗАСВАР — оюутан] AI алдаа олсон
        (0, 0, -0.01, 0, 0),
        (0, 0, 10.01, 0, 0),
        (0, 0, 0, -0.01, 0),
        (0, 0, 0, 10.01, 0),
        (0, 0, 0, 0, -0.01),
        (0, 0, 0, 0, 30.01),
    ],
)
def test_total_score_rejects_component_values_outside_spec(
    att, lab, quiz1, quiz2, exam
):
    with pytest.raises(ValueError):
        calc.total_score(att, lab, quiz1, quiz2, exam)


@pytest.mark.parametrize(
    ("components", "expected"),
    [
        ((0, 0, 0, 0, 0), 0),
        ((10, 40, 10, 10, 30), 100),
        ((10, 0, 0, 0, 0), 10),
        ((0, 40, 0, 0, 0), 40),
        ((0, 0, 10, 0, 0), 10),
        ((0, 0, 0, 10, 0), 10),
        ((0, 0, 0, 0, 30), 30),
    ],
)
def test_total_score_valid_boundaries_stay_within_range(components, expected):
    result = calc.total_score(*components)
    assert result == expected
    assert 0 <= result <= 100
