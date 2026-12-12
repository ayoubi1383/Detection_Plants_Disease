# معماری سامانه (Architecture)

سه بخش، یک مخزن (monorepo):

```
frontend/  (Vue 3 + Vite + Tailwind)   →  رابط کاربری
backend/   (FastAPI)                    →  API + پردازش + اجرای مدل
ml/        (TensorFlow/Keras)           →  داده، آموزش، ارزیابی، Grad-CAM
data/      (color/grayscale/segmented)  →  دیتاست PlantVillage (خارج از git)
docs/      →  مستندات
```

## جریان داده (proposal §10)

```
کاربر تصویر را انتخاب می‌کند
      │  (بررسی اولیهٔ فرمت/ابعاد در مرورگر)
      ▼
frontend  ──POST /api/v1/predict (multipart)──▶  backend
                                                  │
        ┌─────────────────────────────────────────┤
        │ image_validator   (فرمت، حجم، ابعاد)     │
        │ quality_checker   (وضوح/نور/رزولوشن)     │
        │ preprocessing     (resize 224 + normalize)│
        │ predictor         (مدل Keras، ۲۱ کلاس)    │
        │ gradcam_service   (ناحیهٔ بیمار)          │
        │ damage_estimator  (درصد آسیب)             │
        │ low_confidence    (دلایل اطمینان کم)      │
        │ recommendation_service (توصیه‌ها)         │
        └─────────────────────────────────────────┤
                                                  ▼
                              پاسخ JSON  →  frontend (نمایش نتیجه)
```

## نگاشت گردش‌کار به سرویس‌ها

| مرحله (proposal §10) | سرویس بک‌اند | کامپوننت فرانت |
|---|---|---|
| ۱ آپلود برگ | `image_validator.py` | `UploadScreen.vue` |
| ۳ کیفیت تصویر | `quality_checker.py` | نتایج (`image_quality`) |
| ۲/۴/۵ گیاه، سالم/بیمار، بیماری | `predictor.py` | `ResultsScreen.vue` |
| ۶ درصد آسیب | `damage_estimator.py` | `ResultsScreen.vue` |
| ۷ ناحیهٔ بیمار | `gradcam_service.py` | `ResultsScreen.vue` (heatmap) |
| ۸ درصد اطمینان | `predictor.py` | `ResultsScreen.vue` |
| ۹ دلیل اطمینان کم | `low_confidence.py` | `ResultsScreen.vue` |
| ۱۰ پیشنهاد/توصیه | `recommendation_service.py` | `ResultsScreen.vue` |
| خطا/ناشناخته | `predict.py` (status) | `ErrorScreen.vue` |

## استقلال سه بخش (بدون تداخل)

- **قرارداد واحد:** فقط `POST /api/v1/predict` + فایل‌های `class_names.json`/`labels.json`.
- **منبع حقیقت برچسب‌ها:** `ml/models/class_names.json`؛ با `scripts/sync_artifacts.ps1` به بک‌اند کپی می‌شود.
- **فرانت** فقط از `src/services/api.js` با بک‌اند صحبت می‌کند (proxy ویت در dev).
- **بک‌اند** هیچ وابستگی‌ای به کد `ml/` ندارد (فقط فایل مدل را می‌خواند).

## توسعه‌پذیری (خواندن داده/مدل از API در آینده)

`backend/app/services/model_repository.py` اینترفیس `ModelRepository` را تعریف می‌کند:

- `LocalModelRepository` (پیش‌فرض): از فایل‌های محلی می‌خواند.
- `RemoteModelRepository` (آماده): مدل و برچسب‌ها را از URL دانلود می‌کند.

با تنظیم `PDD_MODEL_SOURCE=remote` و `PDD_KERAS_MODEL_URL=...` بدون تغییر مسیرها/سرویس‌ها،
منبع مدل به API/ذخیره‌سازی ابری منتقل می‌شود. به‌همین‌ترتیب `class_names_source`.
