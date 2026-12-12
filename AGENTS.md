# AGENTS.md — commands for this repo

Python interpreter lives in the project venv: `MyAiVenv\Scripts\python.exe` (Python 3.12).

## ML pipeline (run from repo root)
- Prepare data:      `MyAiVenv\Scripts\python.exe ml\src\prepare_data.py`
- Train:             `MyAiVenv\Scripts\python.exe ml\src\train.py`  (`--quick`, `--no-finetune`, `--epochs-head N`, `--epochs-finetune N`)
- Evaluate:          `MyAiVenv\Scripts\python.exe ml\src\evaluate.py`
- Single image:      `MyAiVenv\Scripts\python.exe ml\src\predict.py --image <path>`
- Grad-CAM:          `MyAiVenv\Scripts\python.exe ml\src\gradcam.py --image <path>`
- Robustness tests:  `MyAiVenv\Scripts\python.exe ml\src\robustness_tests.py`
- Leaf/non-leaf data: `MyAiVenv\Scripts\python.exe ml\src\prepare_leaf_data.py` (downloads CIFAR-10 negatives + synthetic)
- Leaf detector:     `MyAiVenv\Scripts\python.exe ml\src\train_leaf_detector.py` (writes `ml/models/leaf_detector.keras` + `leaf_detector_meta.json`)

## Backend (run from `backend/`)
- Tests:   `..\MyAiVenv\Scripts\python.exe -m pytest -q`
- Dev:     `..\MyAiVenv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000`

## Frontend (run from `frontend/`)
- Dev:   `npm run dev`
- Build: `npm run build`
- Lint:  `npm run lint`
- E2E:   `npm run test:e2e`

## System test (run from repo root)
- `powershell -ExecutionPolicy Bypass -File scripts\run_system_tests.ps1`
- Sync model labels to backend: `powershell -ExecutionPolicy Bypass -File scripts\sync_artifacts.ps1`

Always run backend pytest and `npm run lint` before committing.
