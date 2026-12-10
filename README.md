# Lab13 — Автомат тест үүсгэлт — Pynguin, Hypothesis, LLM

- Оюутан: Z.Ankhbayar
- Код: B232270029

## Орчин

```
$ python3 --version
Python 3.14.4
$ pip freeze | grep -iE "pynguin|hypothesis|pytest|mutmut"
hypothesis==6.170.36
mutmut==3.10.0
pynguin==0.48.0
pytest==8.4.2
pytest-cov==7.1.0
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
тэмдэглэсэн `assert var_0 == 100` маягийн шалгалт, (2) `ValueError` гарсан дуудлагыг `pytest.raises(ValueError)`-д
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

## Хэсэг C: LLM — хоёр AI-гийн уралдаан

| | AI1 | AI2 |
|---|---|---|
| AI туслах | Claude (Claude Code CLI 2.1.341) | OpenAI Codex (Codex CLI 0.166.0) |
| Загвар | `claude-sonnet-5-5`, effort medium | `gpt-6-luna`, reasoning effort xhigh |
| Огноо | 2026-12-10 | 2026-12-10 |
| Prompt | `prompts/ai1.md` | `prompts/ai2.md` |
| Тест | `tests_ai1/` | `tests_ai2/` |

Хоёр AI-д үг үсгээр ижил Prompt 1-ийг, `calc.py`-г спецификацитай нь хамт өгсөн. AI тус бүрийг хоосон хавтсанд
ажиллуулсан тул README, Pynguin/Hypothesis-ийн тестийг хараагүй; команд ажиллуулаагүй, зөвхөн тестийн файлын текст буцаасан.
Хариуг тэр чигээр нь хадгалаад ажиллуулсан (улаан гаралт: `results/pytest-ai*-raw.txt`).

### Улаан тестийн ангилал

Улаан тест бүрийн алдааны мөр ижил: `E   Failed: DID NOT RAISE <class 'ValueError'>` — AI спекийн дагуу `ValueError`
хүлээсэн, код өгөөгүй.

| AI | Тест | Дуудлага | Алдааны мөр | Аль нь буруу | Юу хийсэн |
|---|---|---|---|---|---|
| AI1 | `test_total_score_above_limit_raises[0.01-lab-40]` | `total_score(att=5, lab=40.01, quiz1=5, quiz2=5, exam=15)` | DID NOT RAISE ValueError | **Код** (спек: лаб 0-40) | `xfail(strict=True)` |
| AI1 | `test_total_score_above_limit_raises[1-lab-40]` | `total_score(att=5, lab=41, quiz1=5, quiz2=5, exam=15)` | DID NOT RAISE ValueError | **Код** (спек: лаб 0-40) | `xfail(strict=True)` |
| AI1 | `test_total_score_never_exceeds_100` | `total_score(10, 50, 10, 10, 30)` (110 буцаана) | DID NOT RAISE ValueError | **Код** (спек: лаб 0-40, буцаах утга үргэлж 0-100) | `xfail(strict=True)` |
| AI2 | `test_total_score_rejects_component_values_outside_spec[0-40.01-0-0-0]` | `total_score(0, 40.01, 0, 0, 0)` | DID NOT RAISE ValueError | **Код** (спек: лаб 0-40) | `xfail(strict=True)` |
| AI1 (Prompt 2) | `test_letter_grade_nan_raises` | `letter_grade(nan)` ("F" буцаана) | DID NOT RAISE ValueError | **Код** — доорх тайлбарыг үз | `xfail(strict=True)` |
| AI1 (Prompt 2) | `test_gpa_nan_score_raises` | `gpa([90, nan])` (2.0 буцаана) | DID NOT RAISE ValueError | **Код** — доорх тайлбарыг үз | `xfail(strict=True)` |
| AI1 (Prompt 2) | `test_scholarship_nan_raises[gpa]`, `[credits]` | `scholarship(nan, 15, False)` (0), `scholarship(3.5, nan, False)` (50) | DID NOT RAISE ValueError | **Код** — доорх тайлбарыг үз | `xfail(strict=True)` |
| AI1 (Prompt 2) | `test_total_score_nan_raises[att, lab, quiz1, quiz2, exam]` | нэг талбар нь `nan` (nan буцаана) | DID NOT RAISE ValueError | **Код** — доорх тайлбарыг үз | `xfail(strict=True)` |

- **Hallucination (AI-гийн хүлээлт спекийг зөрчсөн):** хоёр AI-д хоёуланд нь 0. Улаан гарсан тест бүрийн хүлээлт
  спектэй таарч байсан тул нэг ч тестийг засаагүй, хасаагүй, устгаагүй.
- **Нуугдсан алдаа (лабын дээд зааг):** AI1-ийн 3 тест, AI2-ийн 1 тест барьсан. Бүгдийг `LAB_BUG = pytest.mark.xfail(strict=True, ...)`-ээр
  тэмдэглэсэн. AI1-ийн `test_total_score_above_limit_raises` нь `field × offset` давхар параметртэй, `lab=140` тохиолдол
  ногоон гардаг тул зөвхөн унадаг хоёр тохиолдолд `request.applymarker(LAB_BUG)` ашигласан.
- **NaN-ы 9 тохиолдол (AI1, Prompt 2):** спек NaN-ыг нэрлэж заагаагүй (AI өөрөө docstring-дээ ингэж тэмдэглэсэн).
  Гэхдээ AI-гийн хүлээлт спекийг ЗӨРЧӨӨГҮЙ: NaN нь 0-100 (0-4, 0+) мужийн алинд ч багтахгүй тул «гадуур бол ValueError»
  гэсэн заалтад хамаарна; `total_score` NaN буцааж байгаа нь «буцаах утга ҮРГЭЛЖ 0-100» гэснийг үгчлэн зөрчиж байна.
  Иймд (1) hallucination биш, (2) код спекийг зөрчсөн гэж ангилж, устгалгүй `NAN_GAP = pytest.mark.xfail(strict=True, ...)` болгов.
  Шалтгаан нь `x < lo or x > hi` хэлбэрийн шалгалт — NaN-тай харьцуулалт бүр `False`. Энэ бол зориуд суулгасан лабын
  алдаанаас тусдаа, спекийн тодорхойгүй хэсэгт хамаарах асуудал.

### Хэмжүүрээр давталт (хамралт)

Prompt 1-ийн тестүүд хоёр AI-д хоёуланд нь аль хэдийн 100% хамралттай гарсан — `term-missing`-ийн Missing багана ХООСОН.
Иймд Prompt 2-т хамралтын хүснэгтийг тэр чигээр нь өгч, «дутуу мөр байвал хамар, байхгүй бол одоогийн тестэд ороогүй
оролтын ангилал, зааг утгыг нөх» гэж хүссэн (нэг давталт).

```
$ python covpct.py results/cov-ai1-before.json
results/cov-ai1-before.json: Line 39/39 = 100.0%  Branch 30/30 = 100.0%
$ python covpct.py results/cov-ai1-after.json
results/cov-ai1-after.json: Line 39/39 = 100.0%  Branch 30/30 = 100.0%
$ python covpct.py results/cov-ai2-before.json
results/cov-ai2-before.json: Line 39/39 = 100.0%  Branch 30/30 = 100.0%
$ python covpct.py results/cov-ai2-after.json
results/cov-ai2-after.json: Line 39/39 = 100.0%  Branch 30/30 = 100.0%
```

| | AI1 өмнө | AI1 дараа | AI2 өмнө | AI2 дараа |
|---|---|---|---|---|
| Тестийн тоо | 355 | 463 (+108) | 55 | 62 (+7) |
| Үр дүн | 352 passed, 3 xfailed | 451 passed, 12 xfailed | 54 passed, 1 xfailed | 61 passed, 1 xfailed |
| Line % | 39/39 = 100.0% | 39/39 = 100.0% | 39/39 = 100.0% | 39/39 = 100.0% |
| Branch % | 30/30 = 100.0% | 30/30 = 100.0% | 30/30 = 100.0% | 30/30 = 100.0% |
| Нотолгоо | `results/pytest-ai1-before.txt`, `cov-ai1-before.json` | `results/pytest-ai1-after.txt`, `cov-ai1-after.json` | `results/pytest-ai2-before.txt`, `cov-ai2-before.json` | `results/pytest-ai2-after.txt`, `cov-ai2-after.json` |

Ангиллын өмнөх түүхий (улаан) гаралт: `results/pytest-ai1-raw.txt` (3 failed, 352 passed), `results/pytest-ai2-raw.txt`
(1 failed, 54 passed), Prompt 2-ын дараа `results/pytest-ai1-raw2.txt` (9 failed, 451 passed, 3 xfailed),
`results/pytest-ai2-raw2.txt` (61 passed, 1 xfailed).

Ажиглалт: хамралт 100% → 100% тул давталт хэмжүүрийг өсгөөгүй, өсгөх зай ч байгаагүй. Гэсэн хэдий ч AI1-ийн нэмэлт
тестүүд NaN-ы асуудлыг гаргаж ирсэн — хамралтын тоонд огт харагдахгүй зүйл. AI2 7 тест нэмсэн, шинэ зүйл олоогүй.
AI1 олон тест бичсэн ч (355-ын 243 нь `itertools.product`-оор үүссэн нэг параметрчилсэн тест) алдааг барьсан нь 3 тест;
AI2 55 тестээрээ мөн адил алдааг 1 тестээр барьсан — тестийн тоо алдаа олох чадвартай шууд хамааралгүй.

### Асуулт: аль нэг AI нуугдсан алдааг олсон уу?

Тийм, ХОЁУЛАА анхны prompt-оор олсон: AI1 `lab=40.01`, `lab=41`, `total_score(10, 50, 10, 10, 30)` гэсэн 3 тестээр,
AI2 `lab=40.01` гэсэн 1 тестээр. AI1 бүр тестийн файлын docstring-д «спецификацид лаб 0-40 гэсэн боловч код 50 хүртэл
зөвшөөрдөг тул ... зарим тест унана» гэж урьдчилан бичсэн.

Яагаад зөвхөн спецификацийг өгсөн үед олох боломжтой вэ: алдаа гэдэг нь код ба спекийн ЗӨРҮҮ. AI-д зөвхөн код өгвөл
«зөв» гэж юу болохыг мэдэх цорын ганц эх сурвалж нь код өөрөө болж, `lab > 50` гэсэн шалгалтыг зорилготой зан төлөв гэж
үзээд `lab=50` хүлээн авагдана гэсэн тест бичнэ — Pynguin-ий адил одоогийн зан төлөвийг царцаана. Docstring-д «лаб 0-40»
гэж бичсэн учраас л AI хүлээгдэх утгыг кодоос биш спекээс авч, хоёрын зөрүүг тест болгож чадсан. Тэмдэглэх зүйл:
docstring-д «зориудаар суулгасан алдаа бий» гэсэн мөр байгаа нь AI-д зөрүү хайх сэжүүр өгсөн байж болно.

## Харьцуулалт ба дүгнэлт

| Арга | Line % | Branch % | Нуугдсан алдааг олсон уу? | Нотолгоо |
|---|---|---|---|---|
| Pynguin | 37/39 = 94.9% | 28/30 = 93.3% | Үгүй (24 passed) | `results/cov-pynguin.json` |
| Hypothesis | 39/39 = 100.0% | 30/30 = 100.0% | Тийм — `total_score(att=0, lab=41, quiz1=0, quiz2=0, exam=0)` → 41 | `results/cov-hypothesis.json`, `results/hypothesis-bug.txt` |
| AI 1 (Claude Sonnet 5.5) | 39/39 = 100.0% | 30/30 = 100.0% | Тийм — 3 тест (`lab=40.01`, `lab=41`, `total_score(10, 50, 10, 10, 30)`) | `results/cov-ai1-after.json`, `results/pytest-ai1-raw.txt` |
| AI 2 (OpenAI Codex gpt-6-luna) | 39/39 = 100.0% | 30/30 = 100.0% | Тийм — 1 тест (`lab=40.01`) | `results/cov-ai2-after.json`, `results/pytest-ai2-raw.txt` |

AI 1 ба AI 2-ын тоо нь давталтын (Prompt 2) дараах `cov-ai*-after.json`-оос.

### Дүгнэлт

1. Pynguin хүний оролцоогүйгээр 60 секундэд 24 тест үүсгэж 94.9% / 93.3% хамралт өгсөн нь хамгийн хямд арга боловч
   assertion нь кодын одоогийн гаралтыг тэмдэглэдэг тул нуугдсан алдааг олоогүй, зарчмын хувьд олох боломжгүй.
2. Hypothesis-д шинж чанарыг спекээс хүн өөрөө гаргах хөдөлмөр шаардагдсан ч алдааг олж, shrinking-ээр хамгийн жижиг
   сөрөг жишээ (`lab=41`, бусад нь 0) өгсөн нь алдааны шалтгааныг шууд харуулсан.
3. Гэхдээ Hypothesis ч шинж чанар ба оролтын мужаас бүрэн хамаарна: зөвхөн спекийн мужид үүсгэсэн «0-100 муж» шинж
   ногоон хэвээр үлдсэн, алдаа нь нэг талбарыг спекээс гадуур гаргасан алдааны гэрээний шинжид л илэрсэн.
4. Хоёр LLM хоёулаа спекийг уншиж анхны prompt-оор заагийн утга (`lab=40.01`, `41`) дээр тест бичээд алдааг барьсан;
   уншихад ойлгомжтой, хүний бичсэнтэй төстэй тест хамгийн хурдан гаргасан арга байв.
5. LLM-ийн сул тал нь гаралтыг хүн заавал шалгах шаардлагатай: улаан тест бүрийг спектэй тулгаж hallucination уу, жинхэнэ
   алдаа уу гэдгийг ангилах ёстой (энэ удаад hallucination 0 байсан ч NaN-ы 9 тохиолдол дээр спекийг тайлбарлах хэрэг гарсан),
   мөн үр дүн нь ажиллуулалт бүрт өөр.
6. Хамралт өндөр байх нь алдаа олно гэсэн үг БИШ: алдаатай 62-р мөрийг дөрвөн арга бүгд ажиллуулсан, Pynguin 94.9%-тай
   байж олоогүй, харин 100%-тай гурав нь хамралтаасаа болж биш, спекээс гарсан oracle-той байсан учраас олсон.
7. Энэ нь Лекц 9-ийн (хамралт) дүгнэлттэй таарна: хамралт нь аль код АЖИЛЛАСНЫГ хэмждэг, үр дүн нь зөв эсэхийг ШАЛГАСАН
   эсэхийг хэмждэггүй — хамрагдаагүй кодыг заахад хэрэгтэй, зайлшгүй боловч хангалтгүй нөхцөл.
8. Лекц 11-ийн (мутацийн тест) үүднээс суулгасан алдаа нь заагийн тогтмолыг сольсон мутанттай (`> 40` → `> 50`) адил:
   Pynguin-ий тестүүд лабыг 41-50 мужид нэг ч удаа дуудаагүй тул ийм мутантыг «алж» чадахгүй — тестийн чанарыг хамралтаар биш,
   assertion нь зан төлөвийн өөрчлөлтийг барьж чадах эсэхээр хэмжих ёстой.
9. Хэрэглээ: Pynguin-ийг тестгүй хуучин кодыг refactor хийхээс өмнө одоогийн зан төлөвийг хамгаалах regression тор болгоход;
   Hypothesis-ийг спек, инвариант нь тодорхой тооцоолол, баталгаажуулалт, парсер, санхүүгийн логикт; LLM-ийг бичгэн спектэй
   шинэ кодын unit тестийн эхний хувилбарыг хурдан гаргахад (хүний хяналттай) хэрэглэнэ.
10. Практикт хослуулах нь зөв: LLM-ээр жишээн тестийн суурийг тавьж, Hypothesis-ээр зааг ба инвариантыг системтэй шалгаж,
    хамралт ба мутацийг зөвхөн дутууг заах хэмжүүр болгон ашиглана.
