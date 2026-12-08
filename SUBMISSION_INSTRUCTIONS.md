# Week 12 Submission Instructions

## Files created / modified (this activity)
- **Modified:** `app.py` — added `POST /api/classify` endpoint, loads `category_model.joblib` once at startup, keeps all existing CRUD routes unchanged.
- **Modified:** `requirements.txt` — added pandas, scikit-learn, joblib, jupyter (kept existing Flask deps).
- **Created:** `products_dataset.csv` — 40 labeled product descriptions (10 per category: Electronics, Food, Clothing, School Supplies).
- **Created:** `Week12_Model_Training.ipynb` — trains/evaluates/saves the model.
- **Generated:** `category_model.joblib` — saved trained Pipeline (TfidfVectorizer + LogisticRegression). Regenerate via the notebook if needed.
- **Created:** `POSTMAN_TEST_GUIDE.md` — 6 test cases with request/response details.
- **Unchanged:** `products.json` and all existing product CRUD behavior.

## 1. Train the model
1. Open a terminal in the project folder.
2. (Recommended) activate the venv: `source venv/bin/activate`
3. Install deps if needed: `pip install -r requirements.txt`
4. Launch Jupyter: `jupyter notebook` (or `jupyter lab`).
5. Open `Week12_Model_Training.ipynb`.
6. Run all cells in order (**Kernel -> Restart & Run All**).
7. Confirm the notebook shows the dataset head/counts, train/test sizes, accuracy, classification report, a sample prediction, and the message `Saved model to category_model.joblib`.
8. This creates/overwrites `category_model.joblib` in the project folder.

> Run the notebook **before** starting Flask so the model file exists.

## 2. Start Flask
From the project folder (venv activated):
```bash
python app.py
```
The API runs at `http://127.0.0.1:5000`. The model is loaded once at startup (you'll see no extra load per request).

## 3. Test the endpoint in Postman
- Endpoint: `POST http://127.0.0.1:5000/api/classify`
- Header: `Content-Type: application/json`
- Body (raw JSON): `{"description": "A wireless gaming mouse with optical sensor and programmable buttons"}`
- Follow `POSTMAN_TEST_GUIDE.md` for all 6 required cases (2 success + 4 error cases).

## 4. Capture required screenshots (actual, from your running app)
- **Notebook results (for PDF):** run the notebook, then screenshot the cells showing (a) dataset load/counts, (b) train/test split sizes, (c) accuracy + classification report, (d) "Saved model to category_model.joblib". You can also Print -> Save as PDF from Jupyter.
- **Postman (for PDF):** for each of the 6 tests, capture the request (URL + body/headers visible) and the response (status code + JSON body). Use clear, readable screenshots from your own running Postman + Flask.
- Combine notebook result screenshots and the 6 Postman screenshots into a single PDF.

## 5. Package for submission
Create a folder/zip containing at least:
- `app.py`
- `products.json`
- `products_dataset.csv`
- `Week12_Model_Training.ipynb`
- `category_model.joblib`
- `requirements.txt`
- `POSTMAN_TEST_GUIDE.md` (optional but helpful)
- The PDF with notebook results + actual Postman screenshots

Do **not** include `venv/` or `__pycache__/` in the submission zip.

## Notes / issues discovered
- Existing error format for CRUD validation is `{"status":"error","errors":{...}}` with 415 for non-JSON and 400 for validation — the new `/api/classify` endpoint follows this same format.
- The project venv did not have ML packages installed; I installed them in `venv` and generated `category_model.joblib`. On another machine, run `pip install -r requirements.txt` before training/running.
- The small 40-row dataset trains fine but yields modest confidence/accuracy (model is correct but simple). This is expected for a small lab dataset; the endpoint returns the model's real `predict_proba()` confidence rounded to 2 decimals.
- Existing CRUD endpoints and `products.json` were not modified.
