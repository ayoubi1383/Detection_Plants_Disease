# Plant Disease Detection — سامانه هوشمند تشخیص بیماری گیاهان از روی تصویر برگ

سامانهٔ MVP سه‌بخشی (monorepo) برای تشخیص بیماری برگ گیاهان از روی عکس، همراه با
**فیلتر آموزش‌دیدهٔ برگ/غیربرگ**، **نقشهٔ حرارتی (Grad-CAM)**، **درصد تخمینی آسیب** و
**توصیه‌های درمانی**.

> نتیجهٔ سامانه تخمینی است و جایگزین تشخیص قطعی کارشناس گیاه‌پزشکی نیست.

---

## فهرست

- [ویژگی‌ها](#ویژگیها)
- [معماری و ساختار پروژه](#معماری-و-ساختار-پروژه)
- [پیش‌نیازها](#پیشنیازها)
- [راه‌اندازی روی یک کامپیوتر جدید (گام‌به‌گام)](#راهاندازی-روی-یک-کامپیوتر-جدید-گامبهگام)
- [اجرای پروژه](#اجرای-پروژه)
- [چه چیزی در مخزن هست و چه چیزی نیست](#چه-چیزی-در-مخزن-هست-و-چه-چیزی-نیست)
- [خط لولهٔ یادگیری ماشین (اختیاری — برای آموزش دوباره)](#خط-لولهٔ-یادگیری-ماشین-اختیاری--برای-آموزش-دوباره)
- [API](#api)
- [تست‌ها](#تستها)
- [Docker (اختیاری)](#docker-اختیاری)
- [رفع اشکال](#رفع-اشکال)
- [محدودیت‌ها](#محدودیتها)

---

## ویژگی‌ها

- **تشخیص ۲۱ کلاس** بیماری/سلامت برای ۵ گیاه (سیب، فلفل، سیب‌زمینی، توت‌فرنگی، گوجه‌فرنگی) با MobileNetV2.
- **دروازهٔ ورودی دومرحله‌ای:**
  1. **کلاسیفایر آموزش‌دیدهٔ برگ/غیربرگ** — اگر تصویر برگ نباشد، همان‌جا رد می‌شود (بدون تشخیص کاذب).
  2. **دروازهٔ اطمینان تشخیص** بر پایهٔ entropy/margin؛ در حالت نامطمئن، «بهترین حدس» + گزینه‌های برتر نمایش داده می‌شود.
- **برگ سالم** → بدون ناحیهٔ آسیب و بدون درصد damage.
- **Grad-CAM ماسک‌دار** روی ناحیهٔ برگ + **درصد آسیب** تخمینی.
- **توصیه‌های درمانی** و هشدارهای کیفیت تصویر.
- **رابط کاربری Vue 3** با صفحهٔ خطا/تلاش مجدد، پیش‌نمایش تصویر و گزارش.

---

## معماری و ساختار پروژه

```
.
├─ frontend/                 # Vue 3 + Vite + Tailwind (PlantCare AI)
├─ backend/                  # FastAPI (اعتبارسنجی، کیفیت، پیش‌بینی، Grad-CAM، توصیه‌ها)
│  └─ app/
│     ├─ api/routes/         # predict.py  →  POST /api/v1/predict
│     ├─ services/           # predictor, leaf_classifier, leaf_detector, gradcam, damage, ...
│     ├─ schemas/            # قرارداد پاسخ (Pydantic)
│     └─ data/               # class_names.json / labels.json / plants.json (همگام با ml/models)
├─ ml/                       # خط لولهٔ ML (TensorFlow/Keras)
│  ├─ src/                   # prepare_data, train, evaluate, prepare_leaf_data, train_leaf_detector, ...
│  ├─ models/                # ✅ مدل‌های آموزش‌دیده (در گیت ذخیره می‌شوند)
│  └─ configs/               # config.yaml, labels.json
├─ data/                     # ❌ دیتاست PlantVillage (در گیت نیست — فقط برای آموزش)
├─ docs/                     # معماری، قرارداد API، محدودیت‌ها، تست دستی
├─ scripts/                  # run_system_tests.ps1, sync_artifacts.ps1, api_smoke.py
├─ requirements.txt          # 📌 freeze کامل وابستگی‌های پایتون (این محیط)
├─ docker-compose.yml        # اجرای اختیاری با Docker
└─ AGENTS.md                 # دستورهای سریع پروژه
```

جریان درخواست:

```
کاربر → frontend → POST /api/v1/predict → backend
      → دروازهٔ برگ (leaf_classifier) → مدل Keras → Grad-CAM + damage → پاسخ JSON → نمایش
```

---

## پیش‌نیازها

| مورد | نسخه |
|------|------|
| Python | **3.12** |
| Node.js | **^22.18 یا >=24.12** (طبق `frontend/package.json`) |
| npm | همراه Node |

> مدل‌های آموزش‌دیده در `ml/models/` داخل مخزن هستند، پس برای **اجرا** به دیتاست نیازی نیست.

---

## راه‌اندازی روی یک کامپیوتر جدید (گام‌به‌گام)

```powershell
# 1) دریافت پروژه
git clone <REPO_URL>
cd new project_Detection_Plants_Disease

# 2) ساخت محیط مجازی (venv در گیت نیست)
py -3.12 -m venv MyAiVenv
MyAiVenv\Scripts\python.exe -m pip install --upgrade pip

# 3) نصب وابستگی‌های پایتون (freeze کامل)
MyAiVenv\Scripts\python.exe -m pip install -r requirements.txt
```

> **جایگزین سبک‌تر/چندسکویی:** به‌جای freeze می‌توانید از فایل‌های منبع استفاده کنید:
> ```powershell
> MyAiVenv\Scripts\python.exe -m pip install -r ml\requirements.txt -r backend\requirements.txt
> ```

سپس [اجرای پروژه](#اجرای-پروژه).

---

## اجرای پروژه

**ترمینال ۱ — بک‌اند (FastAPI):**
```powershell
cd backend
..\MyAiVenv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
# http://localhost:8000/docs  (Swagger)
```

**ترمینال ۲ — فرانت‌اند (Vue + Vite):**
```powershell
cd frontend
npm install        # فقط بار اول (package-lock.json موجود است)
npm run dev        # http://localhost:5173
```

مرورگر را روی `http://localhost:5173` باز کنید، تصویر برگ را بارگذاری و «Analyze» را بزنید.

**تست سریع رفتار:**
- عکس **واقعی برگ** → صفحهٔ نتایج با تشخیص.
- عکس **غیربرگ** (ماشین، پوست، چوب، شیء سبز غیربرگ) → **صفحهٔ خطا** («تصویر برگ نیست»).
- برگ **سالم** → بدون ناحیهٔ آسیب و بدون درصد damage.

---

## چه چیزی در مخزن هست و چه چیزی نیست

| مورد | در گیت؟ | توضیح |
|------|:------:|-------|
| `ml/models/*.keras` (مدل گیاه + مدل برگ) | ✅ | تا پروژه بلافاصله کار کند |
| `ml/models/*.json`, `backend/app/data/*.json` | ✅ | نام کلاس‌ها و برچسب‌ها |
| `frontend/package-lock.json` | ✅ | نصب تکرارپذیر فرانت‌اند |
| `requirements.txt` | ✅ | freeze کامل پایتون |
| `data/` (PlantVillage، ~۹۰۰MB) | ❌ | فقط برای **آموزش دوباره** لازم است |
| `ml/data/` (منفی‌های CIFAR + ساختگی) | ❌ | با `prepare_leaf_data.py` بازتولید می‌شود |
| `MyAiVenv/`, `frontend/node_modules/`, `frontend/dist/` | ❌ | بازتولیدپذیر |

---

## خط لولهٔ یادگیری ماشین (اختیاری — برای آموزش دوباره)

> این بخش فقط اگر بخواهید مدل را از صفر آموزش دهید لازم است. همهٔ اسکریپت‌ها **از ریشهٔ مخزن** اجرا می‌شوند.

**الف) مدل تشخیص بیماری (۲۱ کلاس):**
```powershell
# دیتاست PlantVillage را در data/training و data/validation قرار دهید
MyAiVenv\Scripts\python.exe ml\src\prepare_data.py
MyAiVenv\Scripts\python.exe ml\src\train.py                 # head + fine-tune
MyAiVenv\Scripts\python.exe ml\src\train.py --quick         # اجرای سریع آزمایشی
MyAiVenv\Scripts\python.exe ml\src\evaluate.py
powershell -ExecutionPolicy Bypass -File scripts\sync_artifacts.ps1   # همگام‌سازی JSON با بک‌اند
```

**ب) کلاسیفایر برگ/غیربرگ:**
```powershell
MyAiVenv\Scripts\python.exe ml\src\prepare_leaf_data.py     # بار اول CIFAR-10 را دانلود می‌کند
MyAiVenv\Scripts\python.exe ml\src\train_leaf_detector.py   # می‌نویسد ml/models/leaf_detector.keras + meta
```

آستانهٔ تصمیم فیلتر برگ در `ml/models/leaf_detector_meta.json` (کلید `threshold`) قابل تنظیم است.

---

## API

`POST /api/v1/predict` — ورودی: فایل تصویر (`multipart/form-data`, فیلد `file`).

فیلدهای مهم پاسخ:

| فیلد | توضیح |
|------|-------|
| `status` | `ok` \| `unknown` \| `demo` \| `error` \| `no_leaf` |
| `plant`, `plant_fa` | گیاه تشخیص‌داده‌شده |
| `health` | `healthy` \| `diseased` |
| `disease`, `disease_fa` | بیماری (اگر بیمار) |
| `confidence` | اطمینان پیش‌بینی |
| `low_confidence`, `low_confidence_reasons` | هشدار عدم‌اطمینان + دلایل |
| `candidates` | سه گزینهٔ برتر (در حالت نامطمئن) |
| `quality_reasons` | هشدارهای کیفیت تصویر |
| `damage_percent`, `heatmap_image` | درصد آسیب و تصویر Grad-CAM |
| `recommendations` | توصیه‌های درمانی |

جزئیات کامل: [`docs/api_contract.md`](docs/api_contract.md) · مستندات زنده: `http://localhost:8000/docs`

---

## تست‌ها

```powershell
# بک‌اند
cd backend
..\MyAiVenv\Scripts\python.exe -m pytest -q

# فرانت‌اند (lint + build)
cd ..\frontend
npm run lint
npm run build

# تست سیستم (pytest + ارزیابی مدل + اسموک‌تست زندهٔ API)
cd ..
powershell -ExecutionPolicy Bypass -File scripts\run_system_tests.ps1
```

---

## Docker (اختیاری)

```powershell
docker compose up --build
# backend: http://localhost:8000   frontend: http://localhost:5173
```

`docker-compose.yml` مدل‌ها را از `ml/models/` به‌صورت read-only سوار می‌کند.

---

## رفع اشکال

- **خروجی `status: "demo"`:** مدل بارگذاری نشده. وجود `ml/models/plant_model.keras` را بررسی و بک‌اند را ریاستارت کنید.
- **همهٔ عکس‌ها «برگ نیست» می‌شوند:** مقدار `threshold` را در `ml/models/leaf_detector_meta.json` کمی پایین‌تر بیاورید (مثلاً ۰.۳) و بک‌اند را ریاستارت کنید.
- **خطای پورت:** اگر ۸۰۰۰/۵۱۷۳ اشغال است، پورت دیگری بدهید (`--port 8001`) و `VITE_API_BASE_URL` را تنظیم کنید.
- **TensorFlow روی CPU کند است:** طبیعی است؛ مدل روی CPU هم اجرا می‌شود.

---

## محدودیت‌ها

- مدل روی PlantVillage (پس‌زمینهٔ یکنواخت) آموزش دیده؛ روی عکس‌های واقعیِ خیلی متفاوت ممکن است اطمینان کمتری داشته باشد (در این حالت «بهترین حدس» با هشدار نمایش داده می‌شود).
- کلاسیفایر برگ/غیربرگ روی مجموعهٔ محدودی آموزش دیده و ممکن است روی برخی «اشیای سبزِ غیربرگ» یا نور/زاویهٔ نامتعارف خطا کند.
- فهرست کامل: [`docs/limitations_and_blockers.md`](docs/limitations_and_blockers.md)

---

## مستندات بیشتر

- [`docs/architecture.md`](docs/architecture.md) — معماری و جریان داده
- [`docs/api_contract.md`](docs/api_contract.md) — قرارداد API
- [`docs/class_labels.md`](docs/class_labels.md) — فهرست ۲۱ کلاس
- [`docs/manual_testing.md`](docs/manual_testing.md) — راهنمای تست دستی
- [`AGENTS.md`](AGENTS.md) — دستورهای سریع پروژه
