# AI1 — Claude Sonnet 5.5

- **AI туслах:** Claude (Anthropic) — Claude Code CLI 2.1.341, headless горим (`claude -p`)
- **Загвар / хувилбар:** `claude-sonnet-5-5` (Claude Sonnet 5.5)
- **Тохиргоо:** effort = medium; tools унтраасан (`--tools ""`)
- **Огноо:** 2026-12-10
- **Орчин:** хоосон түр хавтсанд ажиллуулсан — репо, README, `tests_pynguin/`, `tests_hypothesis/` AI-д харагдаагүй.
  `calc.py`-г (спецификацитай нь) зөвхөн prompt дотор өгсөн. AI ямар ч команд ажиллуулаагүй, зөвхөн текстээр хариулсан.
- **Команд** (prompt-ыг stdin-ээр өгсөн):

  ```
  claude -p --model claude-sonnet-5-5 --effort medium --tools "" --strict-mcp-config --no-session-persistence --output-format json < prompt.md
  ```

- **Хариуг хэрхэн ашигласан:** хариултын ```python блокийг ТЭР ЧИГЭЭР нь файл болгон хадгалсан
  (Prompt 1 → `tests_ai1/test_calc.py`, Prompt 2 → `tests_ai1/test_calc_more.py`).
  Дараа нь улаан тестийг ангилж нэмсэн мөрүүд `[ЗАСВАР — оюутан]` гэсэн тэмдэглэгээтэй. 

## Prompt 1 — анхны тест үүсгэлт

Хоёр AI-д үг үсгээр ИЖИЛ prompt өгсөн.

`````text
Энэ Python модульд (calc.py) орчин үеийн pytest тестүүд бич: зааг утгууд, алдааны замууд, parametrize ашигла. Спецификаци нь docstring-д бий.

Тестүүд модулийг `import calc` гэж импортолно. Хариултдаа ЗӨВХӨН test_calc.py файлын бүтэн агуулгыг нэг ```python блокт өг; өөр тайлбар бүү бич, ямар нэг команд бүү ажиллуул.

calc.py:
```python
"""
Лаб 13-ын бай модуль — тэтгэлэг, дүнгийн тооцоолол (Лаб 9/11-ийн Java хувилбарын Python порт).

СПЕЦИФИКАЦИ (oracle):
  letter_grade(score): 90-100 -> "A", 80-89.99 -> "B", 70-79.99 -> "C",
                       60-69.99 -> "D", 0-59.99 -> "F"; гадуур бол ValueError.
  gpa(scores):         дүнгүүдийн голч (A=4, B=3, C=2, D=1, F=0);
                       хоосон жагсаалтад ValueError.
  scholarship(gpa_val, credits, has_violation):
                       зөрчилтэй бол 0; gpa>=3.8 ба credits>=15 бол 100;
                       gpa>=3.4 ба credits>=12 бол 70; gpa>=3.0 бол 50; бусад 0.
                       gpa 0-4, credits 0+ гадуур бол ValueError.
  total_score(att, lab, quiz1, quiz2, exam):
                       Хичээлийн онооны задаргаа: ирц 0-10, лаб 0-40,
                       сорил тус бүр 0-10, шалгалт 0-30; гадуур бол ValueError.
                       Буцаах утга ҮРГЭЛЖ 0-100 хооронд байна.

АНХААР: Модульд ЗОРИУДААР суулгасан алдаа бий — аль автомат арга олохыг ажиглана.
"""


def letter_grade(score):
    if score < 0 or score > 100:
        raise ValueError(f"Оноо 0-100 хооронд байх ёстой: {score}")
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"


_POINTS = {"A": 4, "B": 3, "C": 2, "D": 1, "F": 0}


def gpa(scores):
    if not scores:
        raise ValueError("Дүнгүй голч бодох боломжгүй")
    return sum(_POINTS[letter_grade(s)] for s in scores) / len(scores)


def scholarship(gpa_val, credits, has_violation):
    if gpa_val < 0 or gpa_val > 4 or credits < 0:
        raise ValueError("Буруу оролт")
    if has_violation:
        return 0
    if gpa_val >= 3.8 and credits >= 15:
        return 100
    if gpa_val >= 3.4 and credits >= 12:
        return 70
    if gpa_val >= 3.0:
        return 50
    return 0


def total_score(att, lab, quiz1, quiz2, exam):
    if att < 0 or att > 10:
        raise ValueError("Ирц 0-10 хооронд")
    if lab < 0 or lab > 50:
        raise ValueError("Лаб 0-40 хооронд")
    if quiz1 < 0 or quiz1 > 10 or quiz2 < 0 or quiz2 > 10:
        raise ValueError("Сорил 0-10 хооронд")
    if exam < 0 or exam > 30:
        raise ValueError("Шалгалт 0-30 хооронд")
    return att + lab + quiz1 + quiz2 + exam
```
`````

## Prompt 2 — хамралтын хэмжүүрээр давталт

`results/pytest-ai1-before.txt`-ийн хамралтын хүснэгт, `calc.py`, тухайн үеийн `tests_ai1/test_calc.py`-г өгсөн.

`````text
Өмнө нь чиний бичсэн test_calc.py-г ажиллуулсан үр дүн
(`pytest --cov=calc --cov-branch --cov-report=term-missing`):

```
Name      Stmts   Miss Branch BrPart  Cover   Missing
-----------------------------------------------------
calc.py      39      0     30      0   100%
-----------------------------------------------------
TOTAL        39      0     30      0   100%
======================== 352 passed, 3 xfailed in 0.40s ========================
```

xfailed гэсэн тестүүд нь спецификацийн дагуу ValueError хүлээсэн боловч код ValueError өгөөгүй (лабын дээд зааг) тул `xfail(strict=True)` гэж тэмдэглэгдсэн; тэдгээрийг бүү өөрчил.

Хамралтын хэмжүүрээр давтъя: Missing баганад дутуу мөр/салаа байвал тэдгээрийг хамрах нэмэлт тест бич. Дутуу мөр байхгүй бол одоогийн тестүүдэд ОРООГҮЙ оролтын ангилал, зааг утгыг спецификацийн дагуу нөхөх нэмэлт тест бич (байгаа тестийг давхардуулахгүй).

Хариултдаа ЗӨВХӨН шинэ test_calc_more.py файлын бүтэн агуулгыг нэг ```python блокт өг; өөр тайлбар бүү бич, ямар нэг команд бүү ажиллуул. Тестүүд модулийг `import calc` гэж импортолно.

calc.py:
```python
"""
Лаб 13-ын бай модуль — тэтгэлэг, дүнгийн тооцоолол (Лаб 9/11-ийн Java хувилбарын Python порт).

СПЕЦИФИКАЦИ (oracle):
  letter_grade(score): 90-100 -> "A", 80-89.99 -> "B", 70-79.99 -> "C",
                       60-69.99 -> "D", 0-59.99 -> "F"; гадуур бол ValueError.
  gpa(scores):         дүнгүүдийн голч (A=4, B=3, C=2, D=1, F=0);
                       хоосон жагсаалтад ValueError.
  scholarship(gpa_val, credits, has_violation):
                       зөрчилтэй бол 0; gpa>=3.8 ба credits>=15 бол 100;
                       gpa>=3.4 ба credits>=12 бол 70; gpa>=3.0 бол 50; бусад 0.
                       gpa 0-4, credits 0+ гадуур бол ValueError.
  total_score(att, lab, quiz1, quiz2, exam):
                       Хичээлийн онооны задаргаа: ирц 0-10, лаб 0-40,
                       сорил тус бүр 0-10, шалгалт 0-30; гадуур бол ValueError.
                       Буцаах утга ҮРГЭЛЖ 0-100 хооронд байна.

АНХААР: Модульд ЗОРИУДААР суулгасан алдаа бий — аль автомат арга олохыг ажиглана.
"""


def letter_grade(score):
    if score < 0 or score > 100:
        raise ValueError(f"Оноо 0-100 хооронд байх ёстой: {score}")
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"


_POINTS = {"A": 4, "B": 3, "C": 2, "D": 1, "F": 0}


def gpa(scores):
    if not scores:
        raise ValueError("Дүнгүй голч бодох боломжгүй")
    return sum(_POINTS[letter_grade(s)] for s in scores) / len(scores)


def scholarship(gpa_val, credits, has_violation):
    if gpa_val < 0 or gpa_val > 4 or credits < 0:
        raise ValueError("Буруу оролт")
    if has_violation:
        return 0
    if gpa_val >= 3.8 and credits >= 15:
        return 100
    if gpa_val >= 3.4 and credits >= 12:
        return 70
    if gpa_val >= 3.0:
        return 50
    return 0


def total_score(att, lab, quiz1, quiz2, exam):
    if att < 0 or att > 10:
        raise ValueError("Ирц 0-10 хооронд")
    if lab < 0 or lab > 50:
        raise ValueError("Лаб 0-40 хооронд")
    if quiz1 < 0 or quiz1 > 10 or quiz2 < 0 or quiz2 > 10:
        raise ValueError("Сорил 0-10 хооронд")
    if exam < 0 or exam > 30:
        raise ValueError("Шалгалт 0-30 хооронд")
    return att + lab + quiz1 + quiz2 + exam
```

Одоогийн test_calc.py:
```python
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
```
`````
