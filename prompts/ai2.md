# AI2 — OpenAI Codex (gpt-6-luna)

- **AI туслах:** Codex (OpenAI) — Codex CLI 0.166.0, `codex exec`
- **Загвар / хувилбар:** `gpt-6-luna`
- **Тохиргоо:** reasoning effort = xhigh (Codex CLI-ийн өөрийн тохиргоо); sandbox = read-only
- **Огноо:** 2026-12-10
- **Орчин:** хоосон түр хавтсанд ажиллуулсан — репо, README, `tests_pynguin/`, `tests_hypothesis/` AI-д харагдаагүй.
  `calc.py`-г (спецификацитай нь) зөвхөн prompt дотор өгсөн. AI ямар ч команд ажиллуулаагүй, зөвхөн текстээр хариулсан.
- **Команд** (prompt-ыг stdin-ээр өгсөн):

  ```
  codex exec -m gpt-6-luna -s read-only --skip-git-repo-check --ephemeral -o reply.md - < prompt.md
  ```

- **Хариуг хэрхэн ашигласан:** хариултын ```python блокийг ТЭР ЧИГЭЭР нь файл болгон хадгалсан
  (Prompt 1 → `tests_ai2/test_calc.py`, Prompt 2 → `tests_ai2/test_calc_more.py`).
  Дараа нь улаан тестийг ангилж нэмсэн мөрүүд `[ЗАСВАР — оюутан]` гэсэн тэмдэглэгээтэй. Зарцуулсан токен: Prompt 1 — 17,966; Prompt 2 — 20,850 (Codex CLI-ийн тайлангаар).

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

`results/pytest-ai2-before.txt`-ийн хамралтын хүснэгт, `calc.py`, тухайн үеийн `tests_ai2/test_calc.py`-г өгсөн.

`````text
Өмнө нь чиний бичсэн test_calc.py-г ажиллуулсан үр дүн
(`pytest --cov=calc --cov-branch --cov-report=term-missing`):

```
Name      Stmts   Miss Branch BrPart  Cover   Missing
-----------------------------------------------------
calc.py      39      0     30      0   100%
-----------------------------------------------------
TOTAL        39      0     30      0   100%
======================== 54 passed, 1 xfailed in 0.21s =========================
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
```
`````
