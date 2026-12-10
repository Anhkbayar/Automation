"""Хэсэг B: Hypothesis — calc.py-гийн шинж чанарт суурилсан тестүүд.

Шинж бүр calc.py-гийн толгойн СПЕЦИФИКАЦИас гарсан (кодын одоогийн гаралтаас биш).
Ашигласан төрлүүд: гаралтын олонлог, алдааны гэрээ, монотон, муж/инвариант, метаморф.
"""
import pytest
from hypothesis import example, given, settings, strategies as st

import calc

# ---------------------------------------------------------------- стратеги
valid_score = st.floats(min_value=0, max_value=100, allow_nan=False)
invalid_score = st.one_of(
    st.floats(max_value=0, exclude_max=True, allow_nan=False),
    st.floats(min_value=100, exclude_min=True, allow_nan=False),
)
valid_gpa = st.floats(min_value=0, max_value=4, allow_nan=False)
invalid_gpa = st.one_of(
    st.floats(max_value=0, exclude_max=True, allow_nan=False),
    st.floats(min_value=4, exclude_min=True, allow_nan=False),
)
valid_credits = st.integers(min_value=0, max_value=60)

GRADE_ORDER = {"F": 0, "D": 1, "C": 2, "B": 3, "A": 4}

# total_score-ийн талбар бүрийн СПЕКИЙН муж (кодын биш!)
SPEC = {"att": (0, 10), "lab": (0, 40), "quiz1": (0, 10), "quiz2": (0, 10), "exam": (0, 30)}
FIELDS = list(SPEC)
# Мужаас хэр хол гарахыг заана: 1..WIDE нэгжээр доош эсвэл дээш
WIDE = 1000


def valid_field(name):
    lo, hi = SPEC[name]
    return st.integers(min_value=lo, max_value=hi)


valid_total_args = {name: valid_field(name) for name in FIELDS}


def assert_total_score_rejects(args):
    """total_score(**args) нь ValueError өгөх ёстой; өгөхгүй бол бодит дуудлагыг хэвлэнэ."""
    try:
        result = calc.total_score(**args)
    except ValueError:
        return
    call = ", ".join(f"{k}={v}" for k, v in args.items())
    pytest.fail(f"total_score({call}) нь ValueError өгөөгүй, {result} буцаасан")


# ---------------------------------------------------------------- letter_grade
# 1. ГАРАЛТЫН ОЛОНЛОГ: хүчинтэй оноо бүрт таван үсгийн нэг нь гарна
@given(score=valid_score)
def test_letter_grade_in_valid_set(score):
    assert calc.letter_grade(score) in {"A", "B", "C", "D", "F"}


# 2. АЛДААНЫ ГЭРЭЭ: 0-100-аас гадуур оноо ValueError өгнө
@given(score=invalid_score)
def test_letter_grade_out_of_range_raises(score):
    with pytest.raises(ValueError):
        calc.letter_grade(score)


# 3. МОНОТОН: оноо өсөхөд үсгэн дүн буурахгүй
@given(a=valid_score, b=valid_score)
def test_letter_grade_monotone(a, b):
    low, high = sorted((a, b))
    assert GRADE_ORDER[calc.letter_grade(low)] <= GRADE_ORDER[calc.letter_grade(high)]


# ---------------------------------------------------------------- gpa
# 4. МУЖ/ИНВАРИАНТ: голч үргэлж 0-4 хооронд
@given(scores=st.lists(valid_score, min_size=1))
def test_gpa_in_range(scores):
    assert 0 <= calc.gpa(scores) <= 4


# 5. МЕТАМОРФ: дүнгүүдийн дараалал голчид нөлөөлөхгүй
@given(data=st.data(), scores=st.lists(valid_score, min_size=1))
def test_gpa_permutation_invariant(data, scores):
    shuffled = data.draw(st.permutations(scores))
    assert calc.gpa(shuffled) == calc.gpa(scores)


# 6. МЕТАМОРФ: жагсаалтыг хоёр дахин давтахад голч өөрчлөгдөхгүй
@given(scores=st.lists(valid_score, min_size=1))
def test_gpa_duplicated_list_same(scores):
    assert calc.gpa(scores + scores) == calc.gpa(scores)


# 7. АЛДААНЫ ГЭРЭЭ: нэг л хүчингүй дүн орсон жагсаалт ValueError өгнө
@given(
    before=st.lists(valid_score),
    bad=invalid_score,
    after=st.lists(valid_score),
)
def test_gpa_with_invalid_score_raises(before, bad, after):
    with pytest.raises(ValueError):
        calc.gpa(before + [bad] + after)


def test_gpa_empty_raises():
    with pytest.raises(ValueError):
        calc.gpa([])


# ---------------------------------------------------------------- scholarship
# 8. ГАРАЛТЫН ОЛОНЛОГ: тэтгэлэг зөвхөн 0, 50, 70, 100-ын нэг
@given(gpa_val=valid_gpa, credits=valid_credits, has_violation=st.booleans())
def test_scholarship_in_valid_set(gpa_val, credits, has_violation):
    assert calc.scholarship(gpa_val, credits, has_violation) in {0, 50, 70, 100}


# 9. ИНВАРИАНТ: зөрчилтэй бол голч, кредитээс үл хамааран 0
@given(gpa_val=valid_gpa, credits=valid_credits)
def test_scholarship_violation_gives_zero(gpa_val, credits):
    assert calc.scholarship(gpa_val, credits, True) == 0


# 10. МОНОТОН: голч ба кредит өсөхөд (зөрчилгүй) тэтгэлэг буурахгүй
@given(g1=valid_gpa, g2=valid_gpa, c1=valid_credits, c2=valid_credits)
def test_scholarship_monotone(g1, g2, c1, c2):
    g_low, g_high = sorted((g1, g2))
    c_low, c_high = sorted((c1, c2))
    assert calc.scholarship(g_low, c_low, False) <= calc.scholarship(g_high, c_high, False)


# 11. АЛДААНЫ ГЭРЭЭ: голч 0-4-өөс гадуур бол ValueError
@given(gpa_val=invalid_gpa, credits=valid_credits, has_violation=st.booleans())
def test_scholarship_invalid_gpa_raises(gpa_val, credits, has_violation):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, has_violation)


# 12. АЛДААНЫ ГЭРЭЭ: кредит сөрөг бол ValueError
@given(gpa_val=valid_gpa, credits=st.integers(max_value=-1), has_violation=st.booleans())
def test_scholarship_negative_credits_raises(gpa_val, credits, has_violation):
    with pytest.raises(ValueError):
        calc.scholarship(gpa_val, credits, has_violation)


# ---------------------------------------------------------------- total_score
# 13. МУЖ/ИНВАРИАНТ: хүчинтэй оролтод нийлбэр нь 0-100 хооронд, бүрэлдэхүүнүүдийн нийлбэртэй тэнцүү
@given(**valid_total_args)
def test_total_score_valid_in_range(att, lab, quiz1, quiz2, exam):
    result = calc.total_score(att, lab, quiz1, quiz2, exam)
    assert 0 <= result <= 100
    assert result == att + lab + quiz1 + quiz2 + exam


# 14. АЛДААНЫ ГЭРЭЭ (талбар бүрд, ДООД тал): нэг талбар спекийн доод хилээс доош,
#     бусад нь мужид -> ValueError
@pytest.mark.parametrize("field", FIELDS)
@settings(max_examples=300)
@given(deficit=st.integers(min_value=1, max_value=WIDE), **valid_total_args)
def test_total_score_below_range_raises(field, deficit, att, lab, quiz1, quiz2, exam):
    args = dict(att=att, lab=lab, quiz1=quiz1, quiz2=quiz2, exam=exam)
    args[field] = SPEC[field][0] - deficit
    assert_total_score_rejects(args)


# 15. АЛДААНЫ ГЭРЭЭ (талбар бүрд, ДЭЭД тал): нэг талбар спекийн дээд хилээс дээш,
#     бусад нь мужид -> ValueError
#
# ОЛДСОН АЛДАА (results/hypothesis-bug.txt): field="lab" үед Hypothesis
#   total_score(att=0, lab=41, quiz1=0, quiz2=0, exam=0) -> 41 (ValueError гараагүй)
# гэсэн хамгийн жижиг сөрөг жишээг олсон. Спек: лаб 0-40. calc.py-г засахгүй тул
# жишээг @example-ээр тогтоож, lab-ийн тохиолдлыг xfail(strict=True) болгов:
# алдаа засагдвал XPASS(strict) -> тест улаан болж энэ тэмдэглэгээг авах ёстойг сануулна.
LAB_BUG = pytest.mark.xfail(
    strict=True,
    reason="calc.total_score лаб 41-50-г хүлээн авдаг (спек: 0-40, 40-өөс дээш бол ValueError)",
)


@pytest.mark.parametrize(
    "field", ["att", pytest.param("lab", marks=LAB_BUG), "quiz1", "quiz2", "exam"]
)
@settings(max_examples=300)
@given(excess=st.integers(min_value=1, max_value=WIDE), **valid_total_args)
@example(excess=1, att=0, lab=0, quiz1=0, quiz2=0, exam=0)  # field="lab" үед lab=40+1=41
def test_total_score_above_range_raises(field, excess, att, lab, quiz1, quiz2, exam):
    args = dict(att=att, lab=lab, quiz1=quiz1, quiz2=quiz2, exam=exam)
    args[field] = SPEC[field][1] + excess
    assert_total_score_rejects(args)
