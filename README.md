# Lab13 — Автомат тест үүсгэлт — Pynguin, Hypothesis, LLM

- Оюутан: Z.Ankhbayar
- Код: B232270029

## Орчин

```
$ python --version
Python 3.14.4
```

## Хэсэг A: Pynguin — хайлтад суурилсан үүсгэлт

```
export PYNGUIN_DANGER_AWARE=1
pynguin --project-path . --module-name calc \
  --output-path tests_pynguin --maximum-search-time 60 2>&1 | tee results/pynguin-run.txt
pytest tests_pynguin --cov=calc --cov-branch --cov-report=term-missing \
  --cov-report=json:results/cov-pynguin.json 2>&1 | tee results/pytest-pynguin.txt
python covpct.py results/cov-pynguin.json
```

### Үр дүн

| Хэмжүүр | Утга | Нотолгоо |
|---|---|---|
| Үүссэн тест | 24 (24 passed, 0 failed, 0 xfail) | `results/pytest-pynguin.txt` |
| Line % | 37/39 = 94.9% | `results/cov-pynguin.json` |
| Branch % | 28/30 = 93.3% | `results/cov-pynguin.json` |
| Хамрагдаагүй мөр | `calc.py` 53, 55 (салаа 52→53, 54→55) | `results/pytest-pynguin.txt` |

```
$ python covpct.py results/cov-pynguin.json
results/cov-pynguin.json: Line 37/39 = 94.9%  Branch 28/30 = 93.3%
```

`results/pynguin-run.txt`-д зөвхөн «Experienced timeout from test-case execution» гэсэн 5 анхааруулга бичигдсэн;
үүсгэлт амжилттай дуусаж `tests_pynguin/test_calc.py` үүссэн.

### Үүссэн тестийн ажиглалт

**test_0** — `bytes` оролтоор голч бодуулсан:

```python
def test_0():
    var_0 = calc_.gpa(scores=b"G\x00")
    assert var_0 == pytest.approx(1.0, abs=0.01, rel=0.01)
```

`b"G\x00"`-г давтахад 71 ба 0 гэсэн хоёр бүхэл тоо гарна: 71 → C (2), 0 → F (0), голч нь 1.0.
Хүн дүнгийн жагсаалтыг хэзээ ч `bytes`-ээр өгөхгүй; Pynguin төрлийг санамсаргүй сонгосон.

**test_9** — нэг функцийн гаралтыг огт хамааралгүй функцэд дамжуулсан:

```python
def test_9():
    var_0 = calc_.scholarship(gpa_val=3.8, credits=2750, has_violation=set())
    assert var_0 == 100
    var_5 = calc_.letter_grade(score=var_0)
    assert var_5 == "A"
```

Тэтгэлгийн хувь (100)-ийг `letter_grade`-д оноо болгож өгсөн. Утгын хувьд холбоогүй ч салаа хамрахад тусалсан
тул хайлт үүнийг үлдээсэн. `credits=2750`, `has_violation=set()` зэрэг нь бодит амьдралд байхгүй оролт.

**test_16** — `ValueError` гарахыг шалгасан:

```python
def test_16():
    var_0 = calc_.scholarship(gpa_val=3.8, credits=2750, has_violation=set())
    assert var_0 == 100
    with pytest.raises(ValueError):
        calc_.total_score(att=True, lab=var_0, quiz1=-294, quiz2=var_0, exam=var_0)
```

**Assertion-ууд юуг шалгаж байна вэ?** Хоёрхон төрөл байна: (1) үүсгэх үед функц буцаасан утгыг тэр чигээр нь
тэмдэглэсэн `assert var == <ажиглагдсан утга>`, (2) `ValueError` гарсан дуудлагыг `pytest.raises(ValueError)`-д
ороосон. Аль аль нь спецификациас гараагүй, кодын ОДООГИЙН зан төлөвийг буулгасан regression assertion юм.
Иймээс код өөрчлөгдвөл тест унана, харин код анхнаасаа буруу байсан эсэхийг хэлж чадахгүй.

**Хүний бичсэн тестээс ялгаатай нь:**

- Нэр нь утгагүй (`test_0`, `var_0`, `var_68`) — тест юуг шалгах гэснийг нэрээс мэдэх боломжгүй.
- Оролт нь домэйнд хамаагүй: `bytes`, `set()`, `repr`, `complex(...)`, `credits=2750`, `has_violation=70`.
- Хил дээрх утгыг (89.99/90, gpa 3.4 ба credits 12, лаб 40 гэх мэт) зориуд сонгодоггүй; хайлт салаа хамарсан л бол зогсдог.
- Нэг тестэд хоорондоо хамааралгүй хэд хэдэн функцийг дараалуулж дууддаг (test_6, test_22).
- Давхардал их: `test_0` нь `test_1`, `test_4`, `test_6`, `test_22`-ын эхний мөрүүдтэй, `test_21` нь `test_7`, `test_9`, `test_11`, `test_16`-гийн эхлэлтэй яг ижил.
- Хүлээгдэж буй утга нь спецификациас биш, ажиллуулсан үр дүнгээс авагдсан.

### `@pytest.mark.xfail(strict=True)`

Энэ удаагийн ажиллуулалтад xfail тэмдэгтэй тест НЭГ Ч үүсээгүй (`grep -c xfail tests_pynguin/test_calc.py` → 0),
тиймээс өөрийн файлаас иш татах жишээ алга. Механизмыг гараар шалгасан жишээгээр тайлбарлая:

```
$ python -c "import calc; calc.letter_grade('abc')"
TypeError: '<' not supported between instances of 'str' and 'int'
```

`calc.py` дотор `raise ValueError(...)` гэж ил бичигдсэн тул Pynguin `ValueError`-г «хүлээгдэж буй» exception гэж үзээд
`with pytest.raises(ValueError):`-д ороодог. Харин `TypeError`-г модуль өөрөө хаана ч `raise` хийдэггүй — энэ нь
`"abc" < 0` харьцуулалтаас Python өөрөө шидсэн, «хүлээгдээгүй» exception. Pynguin ийм дуудлагатай тестийг
`@pytest.mark.xfail(strict=True)` гэж тэмдэглээд дуудлагыг ороолгүй үлдээдэг: тест «унах ёстой» гэж бүртгэгдэнэ,
`strict=True` учир хожим exception гарахаа больвол XPASS биш FAILED болж зан төлөв өөрчлөгдсөнийг мэдэгдэнэ.
Энэ нь алдаа олсон гэсэн үг биш: Pynguin санамсаргүй төрлийн оролт (тооны оронд тэмдэгт мөр) өгсөн, спецификаци
ийм оролтын талаар юу ч хэлээгүй. xfail нь зөвхөн «энд миний тайлбарлаж чадахгүй exception гарсан» гэсэн тэмдэглэл.

### Асуулт: Pynguin нуугдсан алдааг олсон уу?

Олоогүй. 24 тест бүгд PASSED, нэг ч уналт, нэг ч xfail алга. Pynguin-д спецификаци (oracle) байхгүй: assertion бүр нь
кодын одоогийн гаралтыг «зөв» гэж тэмдэглэдэг тул код буруу байсан ч тест ногоон гарна — «буруу» гэж хэлэх боломж
түүнд зарчмын хувьд байхгүй.

Алдаатай зан төлөвийг «зөв» гэж хадгалсан тест байгаа эсэхийг шалгахын тулд 24 тестийн assertion бүрийг `calc.py`-гийн
толгойн спецификацитай тулгасан: бүгд спецификацитай таарч байна (ж: амжилттай буцсан `total_score` нь зөвхөн
`test_6`/`test_22`-ын 5.0 ба `test_8`-ын 0). Өөрөөр хэлбэл энэ ажиллуулалтад хайлт алдаатай мужид амжилттай буцах
оролт оноогүй — алдааг олсон ч үгүй, «зөв» гэж царцаасан ч үгүй. Хэрэв онож байсан бол буруу утгыг `assert`-д бичээд
тест ногоон гарах байсан.

Хамралт өндөр (Line 94.9%, Branch 93.3%) гарсан нь зөвхөн эдгээр мөр, салаа АЖИЛЛАСАН гэсэн үг; үр дүн нь
спецификацитай таарч буй эсэхийг шалгасан гэсэн үг биш. Хамралт нь тестийн оролт хэр өргөн тархсаныг хэмждэг болохоос
assertion хэр чанартайг хэмждэггүй. Дээр нь 53, 55-р мөр (тэтгэлгийн 70 ба 50 хувийн салаа) огт ажиллаагүй үлдсэн.

## Хэсэг B: Hypothesis — шинж чанарт суурилсан тест

`tests_hypothesis/test_properties.py` — 16 тест функц (15 шинж чанар + хоосон жагсаалтын 1 энгийн тест),
талбараар параметрчилснаар pytest 24 тест цуглуулна. Шинж бүр `calc.py`-гийн толгойн спецификациас гарсан.

| № | Тест | Төрөл | Функц |
|---|---|---|---|
| 1 | `test_letter_grade_in_valid_set` | гаралтын олонлог | `letter_grade` |
| 2 | `test_letter_grade_out_of_range_raises` | алдааны гэрээ | `letter_grade` |
| 3 | `test_letter_grade_monotone` | монотон | `letter_grade` |
| 4 | `test_gpa_in_range` | муж/инвариант | `gpa` |
| 5 | `test_gpa_permutation_invariant` | метаморф | `gpa` |
| 6 | `test_gpa_duplicated_list_same` | метаморф | `gpa` |
| 7 | `test_gpa_with_invalid_score_raises` (+ `test_gpa_empty_raises`) | алдааны гэрээ | `gpa` |
| 8 | `test_scholarship_in_valid_set` | гаралтын олонлог | `scholarship` |
| 9 | `test_scholarship_violation_gives_zero` | инвариант | `scholarship` |
| 10 | `test_scholarship_monotone` | монотон | `scholarship` |
| 11 | `test_scholarship_invalid_gpa_raises` | алдааны гэрээ | `scholarship` |
| 12 | `test_scholarship_negative_credits_raises` | алдааны гэрээ | `scholarship` |
| 13 | `test_total_score_valid_in_range` | муж/инвариант | `total_score` |
| 14 | `test_total_score_below_range_raises[att, lab, quiz1, quiz2, exam]` | алдааны гэрээ (доод тал) | `total_score` |
| 15 | `test_total_score_above_range_raises[att, lab, quiz1, quiz2, exam]` | алдааны гэрээ (дээд тал) | `total_score` |

Ашигласан 5 өөр төрөл: гаралтын олонлог, алдааны гэрээ, монотон, муж/инвариант, метаморф.

`total_score`-ийн алдааны гэрээг талбар бүрд тусад нь шалгасан (14, 15): таван талбарыг бүгдийг СПЕКИЙН мужид
үүсгээд, параметрээр сонгосон НЭГ талбарыг спекийн доод хилээс 1..1000-аар доош (14) эсвэл дээд хилээс 1..1000-аар
дээш (15) гаргана. Ингэснээр «бусад нь хүчинтэй» нөхцөл үргэлж биелнэ.

### Улаан гаралт — олдсон алдаа

```
pytest tests_hypothesis 2>&1 | tee results/hypothesis-bug.txt
```

Үр дүн: `1 failed, 23 passed`. Унасан тест: `test_total_score_above_range_raises[lab]`. Сөрөг жишээ
(`results/hypothesis-bug.txt`-ээс хуулсан):

```
E       Failed: total_score(att=0, lab=41, quiz1=0, quiz2=0, exam=0) нь ValueError өгөөгүй, 41 буцаасан
E       Failing test case: test_total_score_above_range_raises(
E           # The test always failed when commented parts were varied together.
E           field='lab',
E           excess=1,
E           att=0,  # or any other generated value
E           lab=0,  # or any other generated value
E           quiz1=0,  # or any other generated value
E           quiz2=0,  # or any other generated value
E           exam=0,  # or any other generated value
E       )
```

`field='lab'`, `excess=1` гэдэг нь лабын оноо = спекийн дээд хил 40 + 1 = 41 гэсэн үг (тестийн `lab=0` нь
дарж бичигдэхээс өмнөх хүчинтэй утга). Бодит дуудлага нь эхний мөрөнд хэвлэгдсэн:
`total_score(att=0, lab=41, quiz1=0, quiz2=0, exam=0)`.

**Спецификацитай харьцуулбал:**

| | Спецификаци | `calc.py`-гийн бодит зан төлөв |
|---|---|---|
| `total_score(0, 41, 0, 0, 0)` | лаб 0-40, гадуур бол `ValueError` | 41 буцаана |

Shrinking нь сөрөг жишээг хамгийн жижиг хэлбэрт оруулсан: бусад дөрвөн талбар 0, лаб нь хилээс яг нэгээр хэтэрсэн 41.
Сөрөг жишээг гараар өргөтгөж шалгахад (`python -c "import calc; ..."`): `lab=40` → 40, `lab=41` → 41, `lab=50` → 50,
`lab=51` → `ValueError`. Өөрөөр хэлбэл код лабын дээд хилийг 40 биш 50 гэж шалгаж байна (41-50 хүлээн авагддаг).
Үр дагавар нь «буцаах утга ҮРГЭЛЖ 0-100» гэсэн спекийг ч зөрчинө: `total_score(10, 50, 10, 10, 30)` → 110.

Бусад 23 тест (доод талын 5 талбар, дээд талын `att`, `quiz1`, `quiz2`, `exam` орно) ногоон.

### Сөрөг жишээг тогтоосон нь

Олдсон жишээ зөвхөн `.hypothesis/` (gitignore-д) хавтсанд хадгалагддаг тул `test_total_score_above_range_raises`-д

```python
@example(excess=1, att=0, lab=0, quiz1=0, quiz2=0, exam=0)  # field="lab" үед lab=40+1=41
```

нэмж, `lab` параметрийг `pytest.mark.xfail(strict=True, reason="calc.total_score лаб 41-50-г хүлээн авдаг ...")`-аар
тэмдэглэсэн (`pytest.param("lab", marks=LAB_BUG)`). Ингэснээр clone дээр санамсаргүй үүсгэлтээс үл хамааран жишээ
эхэлж ажиллана; алдаа засагдвал XPASS(strict) болж тест улаан гарна. `calc.py`-г засаагүй.

### Хамралт

```
pytest tests_hypothesis --cov=calc --cov-branch --cov-report=term-missing \
  --cov-report=json:results/cov-hypothesis.json 2>&1 | tee results/pytest-hypothesis.txt
python covpct.py results/cov-hypothesis.json
```

| Хэмжүүр | Утга | Нотолгоо |
|---|---|---|
| Тест | 24 (23 passed, 1 xfailed) | `results/pytest-hypothesis.txt` |
| Line % | 39/39 = 100.0% | `results/cov-hypothesis.json` |
| Branch % | 30/30 = 100.0% | `results/cov-hypothesis.json` |

```
$ python covpct.py results/cov-hypothesis.json
results/cov-hypothesis.json: Line 39/39 = 100.0%  Branch 30/30 = 100.0%
```

Ажиглалт: алдааг олсон нь хамралт биш, ШИНЖ ЧАНАР (спекээс гарсан oracle) ба оролтын муж юм. Pynguin 94.9%/93.3%
хамралттайгаар алдааг олоогүй; Hypothesis-ийн хувьд ч зөвхөн спекийн мужид үүсгэсэн 13-р шинж (0-100 муж) ногоон
хэвээр — лабыг 0-40-д үүсгэж байгаа цагт 41-50 муж хэзээ ч шалгагдахгүй. Алдаа нь зөвхөн нэг талбарыг спекээс
гадуур гаргасан 15-р шинжид л илэрсэн. Шинж ногоон байгаа нь алдаагүйн баталгаа биш.
