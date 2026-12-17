# Ажил 5 — Өгөгдлийн чанар

- **AI:** Claude (Anthropic), загвар Claude Opus 5.5, claude.ai
- **Огноо:** 2026-12-18
- Өгөгдөл бүхэлдээ ЗОХИОМОЛ (DATA_DICTIONARY.md-д заасан) тул AI-д өгсөн.

## 5а — check_staff.py-г гүйцээхэд ашигласан prompt

```
DATA_DICTIONARY.md нь спецификаци. check_staff.py-ийн 6 хэмжүүрийн функцийг толины мөр
бүрээс гаргасан дүрмээр гүйцээ. Функц бүр [(мөрийн_дугаар, "КОД шалтгаан")] буцаана.
Толинд байхгүй дүрэм бүү зохио. Нэг мөрийг хоёр хэмжүүрт давхар бүү тоол:
орлуулагч утга → зөвхөн Completeness, Validity-г утга байгаа үед л.
Мөн test_check_staff.py-д хэмжүүр бүрд олох + false positive тест, зааг утга нэм.
```

AI-ийн санал болгосныг өөрөө шалгаж засварласан зүйлс README-ийн "AI / өөрийн ажил" хэсэгт.

## 5б — AI-тай харьцуулалт

### Prompt

```
Доорх өгөгдлийн толь болон staff.csv-ийн эхний 10 мөрийг хараад өгөгдлийн чанарын
шалгах дүрмүүдийн жагсаалт гарга. Дүрэм бүрийг ISO/IEC 25012-ийн хэмжүүрт хамааруул.

<DATA_DICTIONARY.md-ийн бүтэн агуулга>
<staff.csv-ийн толгой + эхний 10 мөр>
```

### Claude-ийн хариулт (гол хэсэг)

| # | AI-ийн дүрэм | AI-ийн хэмжүүр |
|---|---|---|
| 1 | `staff_id` нь `^S\d{5}$` | Validity |
| 2 | `staff_id` давтагдашгүй | Uniqueness |
| 3 | Заавал талбарууд хоосон биш | Completeness |
| 4 | `lastname`, `firstname` зөвхөн кирилл үсэг ба `-` | Validity |
| 5 | Нэрийн эхэнд/төгсгөлд зай байхгүй | Consistency |
| 6 | `unit_id` нь units.csv-д байна | Accuracy |
| 7 | `unit_name` нь `unit_id`-ийн нэртэй таарна | Accuracy |
| 8 | `job_title` зөвшөөрөгдсөн 11 утгын нэг | Validity |
| 9 | `education` ∈ {Бакалавр, Магистр, Доктор} | Validity |
| 10 | `email` формат `local@domain.tld` | Validity |
| 11 | `email` давтагдашгүй | Uniqueness |
| 12 | `email`-ийн local хэсэг нэртэй таарна (`firstname.l@...`) | Consistency |
| 13 | `ext_phone` яг 4 орон | Validity |
| 14 | `room` нь `^\d{3}[а-я]?$` | Validity |
| 15 | `hire_date` нь YYYY-MM-DD, as-of-оос хойш биш | Validity |
| 16 | `hire_date <= updated_at` | Consistency |
| 17 | `updated_at < 2024-09-01` бол хуучирсан | Timeliness |
| 18 | `updated_at` as-of-оос хойш биш | Validity |
| 19 | `email`-ийн домэйн `example.edu` байна | Consistency |

## 5б — хоёр дахь AI: Gemini

- **AI:** Gemini (Google, Chrome-ийн "Ask Gemini"), 2026-12-18
- **Prompt ба оролт:** Claude-д өгсөнтэй ижил (DATA_DICTIONARY.md + staff.csv-ийн толгой ба эхний 10 мөр). `units.csv` өгөөгүй.

### Gemini-ийн хариултын гол хэсэг (товчилсон)

| Хэмжүүр | Gemini-ийн дүрэм |
|---|---|
| Uniqueness | Бүх талбараар ижил мөр → доод хуулбар; ижил `staff_id` өөр хүнд → доод мөр |
| Completeness | Заавал 10 талбарт орлуулагч утга (хоосон, зай, `-`, `0`, `мэдээлэл байхгүй`, typo-той "байхгүй"); `ext_phone`, `room`-д орлуулагч утга |
| Validity | `staff_id` = S+5 орон; `job_title` 11 утга; `education` 3 утга; email нэг нүдэнд яг нэг, `локал@домэйн.tld`; `ext_phone` 4 орон; `room` 3 орон (+ кирилл жижиг үсэг); `hire_date` YYYY-MM-DD, as-of-оос хойш биш; `updated_at` YYYY-MM-DD |
| Consistency | `lastname`, `firstname` зөвхөн кирилл + `-`, илүү зайгүй; `hire_date <= 2026-09-01` |
| Accuracy | `unit_id` units.csv-д; `unit_name` яг таарах |
| Timeliness | `updated_at < 2024-09-01` → хуучирсан |

Gemini-ийн тодруулах асуулт: units.csv өгөөгүй; `405в` зөвшөөрөгдөх үү; `N/A`, `null` орлуулагч уу; `updated_at`-ийн `hire_date` ба as-of-той харьцаа.

Gemini "эхний 10 мөр" гэсэн ч 11 өгөгдлийн мөр уншсан бөгөөд `405в`-г "11-р мөр" гэж буруу дугаарласан (файлын мөр 12).