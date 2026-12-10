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
