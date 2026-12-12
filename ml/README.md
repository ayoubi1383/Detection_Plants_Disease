# ML pipeline

TensorFlow/Keras + **MobileNetV2** transfer learning، ۲۱ کلاس، ورودی ۲۲۴×۲۲۴.

## ساختار

```
ml/
  configs/config.yaml     تنظیمات (مسیرها، پارامترهای آموزش، آستانه)
  configs/labels.json     منبع حقیقت برچسب‌ها (canonical ↔ raw ↔ فارسی)
  src/
    config.py             بارگذاری تنظیمات + مسیرها
    labels.py             توابع برچسب
    dataset_utils.py      اسکن دیتاست + هش
    select_classes.py     نگه‌داشتن ۵ گیاه (۲۱ کلاس)
    prepare_data.py       ساخت train/val/test (نشتی‌زدایی با SHA-1)
    augment.py            خط لولهٔ tf.data + augmentation + سه‌واریانتی
    model.py              ساخت مدل MobileNetV2 + سر طبقه‌بندی
    train.py              آموزش دومرحله‌ای (head + fine-tune)
    evaluate.py           معیارها + ماتریس درهم‌ریختگی + ارزیابی واریانت‌ها
    gradcam.py            نقشهٔ توجه مدل
    predict.py            پیش‌بینی تک‌تصویر (CLI)
    robustness_tests.py   تست عوامل کاهش دقت (proposal §11)
    export_model.py       خروجی ONNX (اختیاری)
  models/                 plant_model.keras, class_names.json, labels.json
  reports/                metrics.json, confusion_matrix.png, robustness_tests/
  data/processed/         train.csv, val.csv, test.csv, manifest.csv, summary.json
```

## جداسازی داده (بدون نشت)

- `data/training/color` → تقسیم طبقه‌بندی‌شدهٔ ۸۵٪ آموزش / ۱۵٪ اعتبارسنجی
- `data/validation/color` → مجموعهٔ **آزمون** نگه‌داشته‌شده (دست‌نخورده)
- حذف تصاویر تکراری با SHA-1 (داخل هر گروه و بین train/test)

## مقابله با بیش‌برازش (overfit)

- Transfer learning با backbone منجمد و سپس fine-tune لایه‌های بالایی با LR کم
- Augmentation هندسی/نوری + شبیه‌سازی واریانت (خاکستری/segmented)
- `class_weight` متوازن برای کلاس‌های کم‌تعداد
- Label smoothing، EarlyStopping، ReduceLROnPlateau، ذخیرهٔ بهترین مدل

## دستورات

```powershell
MyAiVenv\Scripts\python.exe ml\src\prepare_data.py
MyAiVenv\Scripts\python.exe ml\src\train.py --no-finetune      # سریع
MyAiVenv\Scripts\python.exe ml\src\train.py                    # کامل
MyAiVenv\Scripts\python.exe ml\src\evaluate.py
MyAiVenv\Scripts\python.exe ml\src\robustness_tests.py
```
