# فهرست کلاس‌ها (۲۱ کلاس، ۵ گیاه)

مدل ۲۱ کلاس تفصیلی را پیش‌بینی می‌کند؛ نام گیاه و وضعیت سالم/بیمار از نام کلاس استخراج می‌شود
(`ml/configs/labels.json` منبع حقیقت).

| # | Canonical class | گیاه | وضعیت | نام فارسی بیماری |
|---|---|---|---|---|
| 1 | Apple_Apple_Scab | Apple | diseased | جرب سیب |
| 2 | Apple_Black_Rot | Apple | diseased | پوسیدگی سیاه |
| 3 | Apple_Cedar_Apple_Rust | Apple | diseased | زنگ سرو-سیب |
| 4 | Apple_Healthy | Apple | healthy | سالم |
| 5 | Pepper_Bacterial_Spot | Pepper | diseased | لکه باکتریایی |
| 6 | Pepper_Healthy | Pepper | healthy | سالم |
| 7 | Potato_Early_Blight | Potato | diseased | سوختگی زودرس |
| 8 | Potato_Healthy | Potato | healthy | سالم |
| 9 | Potato_Late_Blight | Potato | diseased | سوختگی دیررس |
| 10 | Strawberry_Healthy | Strawberry | healthy | سالم |
| 11 | Strawberry_Leaf_Scorch | Strawberry | diseased | سوختگی برگ |
| 12 | Tomato_Bacterial_Spot | Tomato | diseased | لکه باکتریایی |
| 13 | Tomato_Early_Blight | Tomato | diseased | سوختگی زودرس |
| 14 | Tomato_Healthy | Tomato | healthy | سالم |
| 15 | Tomato_Late_Blight | Tomato | diseased | سوختگی دیررس |
| 16 | Tomato_Leaf_Mold | Tomato | diseased | کپک برگ |
| 17 | Tomato_Septoria_Leaf_Spot | Tomato | diseased | لکه سپتوریایی |
| 18 | Tomato_Spider_Mites | Tomato | diseased | کنه تارعنکبوتی |
| 19 | Tomato_Target_Spot | Tomato | diseased | لکه هدفی |
| 20 | Tomato_Mosaic_Virus | Tomato | diseased | ویروس موزاییک |
| 21 | Tomato_Yellow_Leaf_Curl_Virus | Tomato | diseased | ویروس پیچیدگی زرد برگ |

> کلاس `Unknown` آموزش داده نمی‌شود؛ با آستانهٔ اطمینان `0.70` در بک‌اند تعیین می‌شود.
> ترتیب `classes` در `ml/models/class_names.json` و `backend/app/data/class_names.json` باید یکسان باشد.
