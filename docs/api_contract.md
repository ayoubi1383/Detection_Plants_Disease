# قرارداد API (proposal §19.5)

Base URL: `http://localhost:8000` · prefix: `/api/v1`

## GET `/api/v1/health`

```json
{
  "status": "ok",
  "app": "Plant Disease Detection API",
  "version": "0.1.0",
  "model_loaded": true,
  "classes": 21,
  "threshold": 0.7,
  "load_error": null
}
```

## POST `/api/v1/predict`

- Content-Type: `multipart/form-data`
- Field: `file` (JPG/JPEG/PNG/WEBP/BMP، حداکثر ۱۰ مگابایت، حداقل ضلع ۶۴ پیکسل)

### پاسخ موفق (فیلدهای مصرف‌شده توسط فرانت)

```json
{
  "status": "ok",
  "plant": "Apple",
  "plant_fa": "سیب",
  "health": "diseased",
  "disease": "Apple_Apple_Scab",
  "disease_fa": "جرب سیب",
  "confidence": 0.87,
  "low_confidence": false,
  "low_confidence_reasons": [],
  "quality_reasons": [],
  "candidates": [],
  "image_quality": "medium",
  "damage_percent": 25,
  "heatmap_image": "data:image/png;base64,...",
  "recommendations": ["برگ‌های آلوده را جدا کنید.", "..."],
  "disclaimer": "این نتیجه تخمینی است و جایگزین تشخیص قطعی کارشناس گیاه‌پزشکی نیست.",
  "model_ready": true
}
```

`image_quality` ∈ {`high`,`medium`,`acceptable`,`low`} · `health` ∈ {`healthy`,`diseased`}
· `status` ∈ {`ok`,`unknown`,`demo`,`error`,`no_leaf`}

- `status="ok"` یعنی مدل مطمئن است (entropy پایین و margin کافی).
- `status="unknown"` یعنی مدل مطمئن نیست؛ **بهترین حدس** به‌عنوان `plant`/`health`/`disease` برمی‌گردد
  ولی `low_confidence=true`، دلایل در `low_confidence_reasons`، سه گزینهٔ برتر در `candidates`
  (هر کدام `{class_name, plant, health, disease_fa, probability}`) و `damage_percent=0`/`heatmap_image=null`.
  نتیجه رد نمی‌شود.
- `status="demo"` یعنی مدل آموزش‌دیده بارگذاری نشده است.
- `status="no_leaf"` یعنی تصویر هیچ رنگ **سبزِ برگی** ندارد (دروازهٔ سختِ مرحلهٔ اول، پیش از هر
  تشخیصی)؛ `disease`/`heatmap_image` برابر `null`، `damage_percent=0` و فرانت به صفحهٔ خطا می‌رود.
  این تنها حالت «ردِ سخت» است.
- در `healthy`، فیلدهای `disease`/`disease_fa` برابر `null`، `heatmap_image` برابر `null` و
  `damage_percent` برابر `0` است (برگ سالم ناحیهٔ بیماری ندارد).
- `quality_reasons` فقط هشدارهای واقعی کیفیت تصویر را برمی‌گرداند (نه نکات جزئی).

### پاسخ خطا (۴۰۰)

```json
{ "status": "error", "error": "too_small", "message": "ابعاد تصویر بسیار کوچک است ...", "model_ready": true }
```
`error` ∈ {`empty_file`,`too_large`,`bad_format`,`corrupt_image`,`too_small`}
