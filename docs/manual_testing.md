# راهنمای تست دستی (Manual Testing)

## پیش‌نیاز اجرا (دو ترمینال)

ترمینال ۱ — بک‌اند:

```powershell
cd backend
..\MyAiVenv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

ترمینال ۲ — فرانت‌اند:

```powershell
cd frontend
npm run dev
```

مرورگر: `http://localhost:5173`

## سناریوها

1. **آپلود برگ سالم/بیمار**
   - روی ناحیهٔ آپلود کلیک کنید و یک تصویر از `data\validation\color\<class>\...JPG` انتخاب کنید.
   - «Analyze image» را بزنید.
   - انتظار: کارت نتیجه شامل نام گیاه، وضعیت، نام بیماری، درصد اطمینان، کیفیت تصویر،
     درصد آسیب و تصویر ناحیهٔ بیمار (Grad-CAM) و فهرست توصیه‌ها.
2. **حالت دمو (مدل آموزش‌ندیده)**
   - اگر `ml\models\plant_model.keras` وجود نداشته باشد، نتیجه با پیام دمو نمایش داده می‌شود.
3. **تصویر نامعتبر**
   - یک فایل غیر‌تصویری یا تصویر خیلی کوچک انتخاب کنید → پیام خطای مناسب.
4. **اطمینان پایین**
   - یک تصویر نامرتبط (مثلاً منظره) بفرستید → هشدار «اطمینان پایین» همراه دلایل.
5. **صحت پیش‌بینی روی مجموعهٔ آزمون**
   - چند تصویر از `data\validation\color` را به ترتیب برچسب‌شده آزمایش کنید و با نام پوشه مقایسه کنید.

## تست تک‌تصویری از خط فرمان (بدون UI)

```powershell
MyAiVenv\Scripts\python.exe ml\src\predict.py --image data\validation\color\Tomato___healthy\<file>.JPG
MyAiVenv\Scripts\python.exe ml\src\gradcam.py --image data\validation\color\Tomato___Late_blight\<file>.JPG
```

## تست‌های خودکار

```powershell
# تست‌های واحد + ارزیابی + اسموک‌تست زندهٔ API
powershell -ExecutionPolicy Bypass -File scripts\run_system_tests.ps1

# فقط تست‌های بک‌اند
cd backend; ..\MyAiVenv\Scripts\python.exe -m pytest -q
```

## معیارهای موفقیت (proposal §16)

- آپلود/پردازش تصویر بدون خطا انجام شود.
- نتیجه همراه با میزان اطمینان نمایش داده شود.
- مدل روی دادهٔ آزمون عملکرد قابل قبول داشته باشد (`ml\reports\metrics.json`).
- زمان پاسخ‌گویی مناسب باشد (گزارش `latency_s_per_image`).
- رفتار کنترل‌شده در برابر تصویر نامعتبر/ناشناخته.
