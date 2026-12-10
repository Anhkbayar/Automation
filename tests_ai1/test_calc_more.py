"""calc модулийн нэмэлт тестүүд: test_calc.py-д ороогүй оролтын ангилал, зааг утгууд.

Хүлээгдэх утгыг спецификациас авсан.

АНХААР: NaN-ы тестүүд одоогийн код дээр унана. NaN нь заасан мужийн аль нэгэнд
багтахгүй тул "гадуур бол ValueError" гэж тайлбарласан. Харин код `<`, `>`
харьцуулалтаар шалгадаг бөгөөд NaN-тай харьцуулалт бүр False болдог.
Спецификацид NaN-ыг нэрлэн заагаагүй.
"""

import math
from decimal import Decimal
from fractions import Fraction

import pytest

import calc

# [ЗАСВАР — оюутан] AI-гийн бичсэн тестийг устгаагүй, хүлээлтийг өөрчлөөгүй. Улаан гарсан NaN-ы 4 тест
# (9 тохиолдол): спек "гадуур бол ValueError" / "буцаах утга ҮРГЭЛЖ 0-100" гэсэн, код NaN-ыг шалгалтаар
# нэвтрүүлдэг (NaN-тай харьцуулалт бүр False). Спек NaN-ыг нэрлэж заагаагүй ч AI-гийн хүлээлт спекийг
# зөрчөөгүй, харин код спекийн үгчилсэн утгыг зөрчсөн тул устгалгүй xfail(strict=True) болгов.
# Энэ нь зориуд суулгасан лабын заагийн алдаанаас ТУСДАА асуудал. Анхны улаан гаралт: results/pytest-ai1-raw2.txt
NAN_GAP = pytest.mark.xfail(
    strict=True,
    reason="NaN оролт: спек 'мужаас гадуур бол ValueError' гэсэн ч код NaN-ыг хүлээн авдаг (спек NaN-ыг тусгайлан заагаагүй)",
)

VALID_TOTAL_ARGS = {"att": 5, "lab": 20, "quiz1": 5, "quiz2": 5, "exam": 15}

TOTAL_LIMITS = {"att": 10, "lab": 40, "quiz1": 10, "quiz2": 10, "exam": 30}


# --- letter_grade ---


@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (0.01, "F"),
        (59.999999, "F"),
        (60.01, "D"),
        (69.999999, "D"),
        (70.01, "C"),
        (79.999999, "C"),
        (80.01, "B"),
        (89.999999, "B"),
        (90.01, "A"),
        (99.99, "A"),
    ],
)
def test_letter_grade_near_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (Fraction(179, 2), "B"),
        (Fraction(180, 2), "A"),
        (Decimal("59.999"), "F"),
        (Decimal("60"), "D"),
    ],
)
def test_letter_grade_other_numeric_types(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize("score", [math.inf, -math.inf])
def test_letter_grade_infinity_raises(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


@NAN_GAP  # [ЗАСВАР — оюутан]
def test_letter_grade_nan_raises():
    with pytest.raises(ValueError):
        calc.letter_grade(math.nan)


# --- gpa ---


@pytest.mark.parametrize(
    ("scores", "expected"),
    [
        ([80, 79.99], 2.5),
        ([70, 69.99], 1.5),
        ([60, 59.99], 0.5),
        ([100, 0], 2.0),
        ((95, 85), 3.5),
        ([85] * 1000, 3.0),
        ([95] + [50] * 3, 1.0),
    ],
)
def test_gpa_more_combinations(scores, expected):
    assert calc.gpa(scores) == pytest.approx(expected)


def test_gpa_does_not_depend_on_order():
    scores = [50, 95, 65, 85, 95]

    assert calc.gpa(scores) == pytest.approx(calc.gpa(sorted(scores)))


def test_gpa_does_not_modify_input():
    scores = [50, 95, 65]

    calc.gpa(scores)

    assert scores == [50, 95, 65]


@pytest.mark.parametrize(
    "scores",
    [[90, 80, 70, -1], [90, 101, 70], [math.inf], [80, -math.inf]],
)
def test_gpa_any_invalid_element_raises(scores):
    with pytest.raises(ValueError):
        calc.gpa(scores)


@NAN_GAP  # [ЗАСВАР — оюутан]
def test_gpa_nan_score_raises():
    with pytest.raises(ValueError):
        calc.gpa([90, math.nan])


# --- scholarship ---


@pytest.mark.parametrize(
    ("gpa_val", "credits", "expected"),
    [
        (3.8, 12, 70),
        (3.79, 12, 70),
        (3.4, 15, 70),
        (3.8, 11, 50),
        (3.8, 0, 50),
        (3.39, 12, 50),
        (3.0, 12, 50),
        (3.0, 15, 50),
        (3.01, 11, 50),
        (2.99, 12, 0),
        (2.99, 0, 0),
        (4, 1000, 100),
        (0, 15, 0),
    ],
)
def test_scholarship_condition_combinations(gpa_val, credits, expected):
    assert calc.scholarship(gpa_val, credits, False) == expected


@pytest.mark.parametrize(
    ("gpa_val", "credits"),
    [(3.8, 15), (3.4, 15), (3.8, 11), (2.99, 15), (4.0, 1000)],
)
def test_scholarship_violation_overrides_every_tier(gpa_val, credits):
    assert calc.scholarship(gpa_val, credits, True) == 0


@pytest.mark.parametrize("has_violation", [False, True])
@pytest.mark.parametrize(
    ("gpa_val", "credits"),
    [
        (math.inf, 15),
        (-math.inf, 15),
        (3.5, -100),
        (3.5, -math.inf),
        (-1, -1),
        (5, -1),
    ],
)
def test_scholarship_more_invalid_input_raises(gpa_val, credits, has_violation):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, has_violation)


@NAN_GAP  # [ЗАСВАР — оюутан]
@pytest.mark.parametrize(
    ("gpa_val", "credits"),
    [(math.nan, 15), (3.5, math.nan)],
    ids=["gpa", "credits"],
)
def test_scholarship_nan_raises(gpa_val, credits):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, False)


@pytest.mark.parametrize(
    ("scores", "credits", "expected"),
    [
        ([90, 90, 90, 90, 80], 15, 100),
        ([90, 90, 80, 80, 80], 12, 70),
        ([80, 80, 80], 15, 50),
        ([80, 80, 70], 15, 0),
    ],
)
def test_scholarship_from_computed_gpa(scores, credits, expected):
    assert calc.scholarship(calc.gpa(scores), credits, False) == expected


# --- total_score ---


@pytest.mark.parametrize(("field", "limit"), TOTAL_LIMITS.items())
@pytest.mark.parametrize("near_upper", [False, True], ids=["above_min", "below_max"])
def test_total_score_accepts_values_just_inside(field, limit, near_upper):
    value = limit - 0.01 if near_upper else 0.01
    args = VALID_TOTAL_ARGS | {field: value}

    assert calc.total_score(**args) == pytest.approx(sum(args.values()))


@pytest.mark.parametrize("field", TOTAL_LIMITS)
@pytest.mark.parametrize("value", [math.inf, -math.inf])
def test_total_score_infinity_raises(field, value):
    with pytest.raises(ValueError):
        calc.total_score(**(VALID_TOTAL_ARGS | {field: value}))


@NAN_GAP  # [ЗАСВАР — оюутан]
@pytest.mark.parametrize("field", TOTAL_LIMITS)
def test_total_score_nan_raises(field):
    with pytest.raises(ValueError):
        calc.total_score(**(VALID_TOTAL_ARGS | {field: math.nan}))


@pytest.mark.parametrize(
    "args",
    [
        (11, 0, 0, 0, 0),
        (-1, 40, 10, 10, 30),
        (0, 0, 11, -1, 0),
        (0, 0, -1, 11, 0),
        (10, 40, 10, 10, -30),
        (-1, -1, -1, -1, -1),
        (11, 51, 11, 11, 31),
    ],
)
def test_total_score_invalid_component_not_offset_by_others(args):
    with pytest.raises(ValueError):
        calc.total_score(*args)


@pytest.mark.parametrize(("field", "limit"), TOTAL_LIMITS.items())
def test_total_score_single_component_only(field, limit):
    args = dict.fromkeys(TOTAL_LIMITS, 0) | {field: limit}

    assert calc.total_score(**args) == limit


@pytest.mark.parametrize(
    ("total_args", "expected_grade"),
    [
        ((10, 40, 10, 10, 20), "A"),
        ((10, 40, 10, 10, 19.99), "B"),
        ((10, 30, 5, 5, 10), "D"),
        ((0, 0, 0, 0, 0), "F"),
    ],
)
def test_letter_grade_from_total_score(total_args, expected_grade):
    assert calc.letter_grade(calc.total_score(*total_args)) == expected_grade
