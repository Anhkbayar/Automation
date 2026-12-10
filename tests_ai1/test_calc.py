"""calc модулийн тестүүд. Хүлээгдэх утгыг docstring дахь спецификациас авсан.

Тэмдэглэл: спецификацид лаб 0-40 гэсэн боловч код 50 хүртэл зөвшөөрдөг тул
лабын дээд зааг болон нийт онооны 0-100 мужийг шалгах зарим тест унана.
"""

import itertools

import pytest

import calc

# [ЗАСВАР — оюутан] AI-гийн бичсэн тестийг устгаагүй, хүлээлтийг өөрчлөөгүй. Улаан гарсан 3 тест бүгд
# КОД спекийг зөрчсөнөөс (лаб 41-50-г хүлээн авдаг; спек: 0-40) унасан тул xfail(strict=True) болгов.
# Анхны улаан гаралт: results/pytest-ai1-raw.txt
LAB_BUG = pytest.mark.xfail(
    strict=True,
    reason="calc.total_score лаб 40-өөс дээш (50 хүртэл) утгыг хүлээн авдаг; спек: лаб 0-40, гадуур бол ValueError",
)

VALID_TOTAL_ARGS = {"att": 5, "lab": 20, "quiz1": 5, "quiz2": 5, "exam": 15}

TOTAL_LIMITS = {"att": 10, "lab": 40, "quiz1": 10, "quiz2": 10, "exam": 30}


# --- letter_grade ---


@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (100, "A"),
        (95, "A"),
        (90, "A"),
        (89.99, "B"),
        (85, "B"),
        (80, "B"),
        (79.99, "C"),
        (75, "C"),
        (70, "C"),
        (69.99, "D"),
        (65, "D"),
        (60, "D"),
        (59.99, "F"),
        (30, "F"),
        (0, "F"),
    ],
)
def test_letter_grade_boundaries(score, expected):
    assert calc.letter_grade(score) == expected


@pytest.mark.parametrize("score", [-100, -1, -0.01, 100.01, 101, 1000])
def test_letter_grade_out_of_range(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# --- gpa ---


@pytest.mark.parametrize(
    ("scores", "expected"),
    [
        ([95], 4.0),
        ([85], 3.0),
        ([75], 2.0),
        ([65], 1.0),
        ([50], 0.0),
        ([100, 90], 4.0),
        ([0, 59.99], 0.0),
        ([95, 85, 75, 65, 50], 2.0),
        ([90, 89.99], 3.5),
        ([95, 95, 85], 11 / 3),
    ],
)
def test_gpa_average(scores, expected):
    assert calc.gpa(scores) == pytest.approx(expected)


@pytest.mark.parametrize("empty", [[], ()])
def test_gpa_empty_raises(empty):
    with pytest.raises(ValueError):
        calc.gpa(empty)


@pytest.mark.parametrize("scores", [[-1], [101], [90, 80, 100.01], [-0.01, 70]])
def test_gpa_invalid_score_raises(scores):
    with pytest.raises(ValueError):
        calc.gpa(scores)


# --- scholarship ---


@pytest.mark.parametrize(
    ("gpa_val", "credits", "expected"),
    [
        # 100-ийн шатлал
        (4.0, 15, 100),
        (3.8, 15, 100),
        (3.8, 30, 100),
        # 70-ийн шатлал
        (3.8, 14, 70),
        (3.79, 15, 70),
        (3.4, 12, 70),
        (4.0, 12, 70),
        # 50-ийн шатлал
        (4.0, 11, 50),
        (3.4, 11, 50),
        (3.39, 15, 50),
        (3.0, 0, 50),
        (4.0, 0, 50),
        # тэтгэлэггүй
        (2.99, 15, 0),
        (2.99, 100, 0),
        (0.0, 0, 0),
    ],
)
def test_scholarship_tiers(gpa_val, credits, expected):
    assert calc.scholarship(gpa_val, credits, False) == expected


@pytest.mark.parametrize(
    ("gpa_val", "credits"),
    [(4.0, 15), (3.4, 12), (3.0, 0), (0.0, 0)],
)
def test_scholarship_violation_gives_zero(gpa_val, credits):
    assert calc.scholarship(gpa_val, credits, True) == 0


@pytest.mark.parametrize("has_violation", [False, True])
@pytest.mark.parametrize(
    ("gpa_val", "credits"),
    [(-0.01, 15), (4.01, 15), (-1, 0), (5, 15), (3.5, -1)],
)
def test_scholarship_invalid_input_raises(gpa_val, credits, has_violation):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, has_violation)


# --- total_score ---


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        ((0, 0, 0, 0, 0), 0),
        ((10, 40, 10, 10, 30), 100),
        ((5, 20, 5, 5, 15), 50),
        ((1, 2, 3, 4, 5), 15),
        ((9.5, 38.5, 8.25, 7.75, 27.0), 91.0),
    ],
)
def test_total_score_sum(args, expected):
    assert calc.total_score(*args) == pytest.approx(expected)


@pytest.mark.parametrize(("field", "limit"), TOTAL_LIMITS.items())
@pytest.mark.parametrize("at_upper", [False, True], ids=["min", "max"])
def test_total_score_accepts_boundaries(field, limit, at_upper):
    value = limit if at_upper else 0
    args = VALID_TOTAL_ARGS | {field: value}

    assert calc.total_score(**args) == pytest.approx(sum(args.values()))


@pytest.mark.parametrize(("field", "limit"), TOTAL_LIMITS.items())
@pytest.mark.parametrize("offset", [0.01, 1, 100])
def test_total_score_above_limit_raises(field, limit, offset, request):
    # [ЗАСВАР — оюутан] lab=40.01 ба lab=41: код ValueError өгдөггүй -> AI алдаа олсон (lab=140 бол ногоон)
    if field == "lab" and offset in (0.01, 1):
        request.applymarker(LAB_BUG)
    with pytest.raises(ValueError):
        calc.total_score(**(VALID_TOTAL_ARGS | {field: limit + offset}))


@pytest.mark.parametrize("field", TOTAL_LIMITS)
@pytest.mark.parametrize("value", [-0.01, -1, -100])
def test_total_score_negative_raises(field, value):
    with pytest.raises(ValueError):
        calc.total_score(**(VALID_TOTAL_ARGS | {field: value}))


@pytest.mark.parametrize(
    "args",
    list(itertools.product(*[(0, limit / 2, limit) for limit in TOTAL_LIMITS.values()])),
)
def test_total_score_always_within_0_100(args):
    assert 0 <= calc.total_score(*args) <= 100


@LAB_BUG  # [ЗАСВАР — оюутан] total_score(10, 50, 10, 10, 30) -> 110: AI алдаа олсон
def test_total_score_never_exceeds_100():
    # Спецификацийн дагуу лаб=50 нь татгалзагдах ёстой.
    with pytest.raises(ValueError):
        calc.total_score(10, 50, 10, 10, 30)
