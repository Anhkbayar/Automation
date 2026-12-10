#  This file was automatically generated using Pynguin.

import pytest
import sys
import calc

calc_ = sys.modules["calc"]


def test_0():
    var_0 = calc_.gpa(scores=b"G\x00")
    assert var_0 == pytest.approx(1.0, abs=0.01, rel=0.01)


def test_1():
    var_0 = calc_.gpa(scores=b"G\x00")
    assert var_0 == pytest.approx(1.0, abs=0.01, rel=0.01)
    var_64 = calc_.scholarship(gpa_val=var_0, credits=var_0, has_violation=None)
    assert var_64 == 0
    with pytest.raises(ValueError):
        calc_.gpa(scores=var_64)


def test_2():
    var_0 = calc_.scholarship(gpa_val=3.0, credits=False, has_violation=70)
    assert var_0 == 0


def test_3():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"\x1e*\x01\x91\x13u\xe7H~\x00r\xfc\xb4")


def test_4():
    var_0 = calc_.gpa(scores=b"G\x00")
    assert var_0 == pytest.approx(1.0, abs=0.01, rel=0.01)
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=80, credits=var_0, has_violation=var_0)


def test_5():
    with pytest.raises(ValueError):
        calc_.gpa(scores={True, -2831.2})


def test_6():
    var_0 = calc_.gpa(scores=b"G\x00")
    assert var_0 == pytest.approx(1.0, abs=0.01, rel=0.01)
    var_68 = calc_.total_score(
        att=var_0, lab=var_0, quiz1=var_0, quiz2=var_0, exam=var_0
    )
    assert var_68 == pytest.approx(5.0, abs=0.01, rel=0.01)
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=-2575.59, credits=repr, has_violation=var_68)


def test_7():
    var_0 = calc_.scholarship(gpa_val=3.8, credits=2750, has_violation=set())
    assert var_0 == 100
    var_13 = list
    with pytest.raises(ValueError):
        calc_.total_score(att=-1856, lab=var_0, quiz1=var_13, quiz2=(), exam=None)


def test_8():
    var_0 = calc_.scholarship(gpa_val=True, credits=3.4, has_violation=None)
    assert var_0 == 0
    var_11 = calc_.total_score(
        att=var_0, lab=var_0, quiz1=var_0, quiz2=var_0, exam=var_0
    )
    assert var_11 == 0


def test_9():
    var_0 = calc_.scholarship(gpa_val=3.8, credits=2750, has_violation=set())
    assert var_0 == 100
    var_5 = calc_.letter_grade(score=var_0)
    assert var_5 == "A"


def test_10():
    var_0 = calc_.scholarship(gpa_val=3.0, credits=False, has_violation=70)
    assert var_0 == 0
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_0,
            lab=var_0,
            quiz1=2707,
            quiz2=b"b\xb26\xd3j\xb0g\xeb\xd4l\xed",
            exam=complex(-1749.8758839, -3191.337182),
        )


def test_11():
    var_0 = calc_.scholarship(gpa_val=3.8, credits=2750, has_violation=set())
    assert var_0 == 100
    var_13 = set
    with pytest.raises(ValueError):
        calc_.total_score(att=var_0, lab=[], quiz1=var_13, quiz2=[], exam={})


def test_12():
    var_0 = calc_.scholarship(gpa_val=True, credits=3.4, has_violation=None)
    assert var_0 == 0


def test_13():
    with pytest.raises(ValueError):
        calc_.scholarship(gpa_val=True, credits=-852.61, has_violation=None)


def test_14():
    var_0 = calc_.scholarship(gpa_val=3.0, credits=False, has_violation=70)
    assert var_0 == 0
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_0, lab=-1971, quiz1=(), quiz2=789.12, exam=b"\xb3x/6e=\xf8\x0f\xa1"
        )


def test_15():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"=\x81t\x13I\xbe\xe5\x15ZS\x19\xce\x13\xa81*\xac\x87")


def test_16():
    var_0 = calc_.scholarship(gpa_val=3.8, credits=2750, has_violation=set())
    assert var_0 == 100
    with pytest.raises(ValueError):
        calc_.total_score(att=True, lab=var_0, quiz1=-294, quiz2=var_0, exam=var_0)


def test_17():
    with pytest.raises(ValueError):
        calc_.gpa(scores=b"V\x16\xee\x05")


def test_18():
    var_0 = calc_.gpa(scores=(False,))
    assert var_0 == pytest.approx(0.0, abs=0.01, rel=0.01)
    with pytest.raises(ValueError):
        calc_.total_score(att=var_0, lab=var_0, quiz1=var_0, quiz2=var_0, exam=-5465.91)


def test_19():
    var_0 = calc_.scholarship(gpa_val=3.0, credits=False, has_violation=70)
    assert var_0 == 0
    with pytest.raises(ValueError):
        calc_.total_score(att=var_0, lab=var_0, quiz1=-2617, quiz2=-504, exam=var_0)


def test_20():
    var_0 = calc_.scholarship(gpa_val=True, credits=3.4, has_violation=None)
    assert var_0 == 0
    with pytest.raises(ValueError):
        calc_.total_score(att=var_0, lab=var_0, quiz1=var_0, quiz2=var_0, exam=240.58)


def test_21():
    var_0 = calc_.scholarship(gpa_val=3.8, credits=2750, has_violation=set())
    assert var_0 == 100


def test_22():
    var_0 = calc_.gpa(scores=b"G\x00")
    assert var_0 == pytest.approx(1.0, abs=0.01, rel=0.01)
    var_68 = calc_.total_score(
        att=var_0, lab=var_0, quiz1=var_0, quiz2=var_0, exam=var_0
    )
    assert var_68 == pytest.approx(5.0, abs=0.01, rel=0.01)
    var_87 = calc_.scholarship(gpa_val=var_0, credits=var_68, has_violation=None)
    assert var_87 == 0
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_0, lab=var_68, quiz1=var_0, quiz2=-842.74, exam=",|`-s<v`r',~"
        )


def test_23():
    var_0 = calc_.scholarship(gpa_val=True, credits=3.4, has_violation=None)
    assert var_0 == 0
    with pytest.raises(ValueError):
        calc_.total_score(
            att=var_0,
            lab=True,
            quiz1=var_0,
            quiz2=528,
            exam={"F": var_0, "C": var_0, "Буруу оролт": var_0},
        )
