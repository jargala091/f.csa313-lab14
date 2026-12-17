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

### AI-ийн хариулт (гол хэсэг)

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
