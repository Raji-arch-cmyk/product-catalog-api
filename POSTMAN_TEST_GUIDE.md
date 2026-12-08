# POSTMAN Test Guide — `/api/classify`

## Setup
1. Start Flask (see instructions below). Base URL: `http://127.0.0.1:5000`
2. In Postman, create a new request for each test.
3. For JSON tests: set method to `POST`, URL to `http://127.0.0.1:5000/api/classify`, go to **Body** -> **raw** -> **JSON**.
4. For the non-JSON test (Test 6): set **Body** -> **raw** -> **Text** (and/or set `Content-Type: text/plain` in Headers).

Capture screenshots from your running app: for each test, show the request (method, URL, headers/body) and the response (status code + body) in the same screenshot or two clear screenshots.

---

## Test 1 — Valid Electronics description (expect 200)
- **Method/URL:** `POST http://127.0.0.1:5000/api/classify`
- **Header:** `Content-Type: application/json`
- **Body (raw JSON):**
```json
{
  "description": "A wireless gaming mouse with optical sensor and programmable buttons"
}
```
- **Expected status:** `200 OK`
- **Expected response format:**
```json
{
  "category": "Electronics",
  "confidence": 0.43
}
```
(Confidence value may vary slightly depending on the trained model, but should be a number between 0 and 1 rounded to 2 decimals; category should be `Electronics`.)

## Test 2 — Valid Food description (expect 200)
- **Method/URL:** `POST http://127.0.0.1:5000/api/classify`
- **Header:** `Content-Type: application/json`
- **Body (raw JSON):**
```json
{
  "description": "Crunchy potato chips salted snack pack 200 grams"
}
```
- **Expected status:** `200 OK`
- **Expected response format:**
```json
{
  "category": "Food",
  "confidence": 0.36
}
```
(Category should be `Food`; confidence is a number rounded to 2 decimals.)

## Test 3 — Missing description (expect 400)
- **Method/URL:** `POST http://127.0.0.1:5000/api/classify`
- **Header:** `Content-Type: application/json`
- **Body (raw JSON):**
```json
{}
```
- **Expected status:** `400 BAD REQUEST`
- **Expected response:**
```json
{
  "status": "error",
  "errors": {
    "description": "Description is required."
  }
}
```

## Test 4 — Description with wrong data type (expect 400)
- **Method/URL:** `POST http://127.0.0.1:5000/api/classify`
- **Header:** `Content-Type: application/json`
- **Body (raw JSON):**
```json
{
  "description": 12345
}
```
- **Expected status:** `400 BAD REQUEST`
- **Expected response:**
```json
{
  "status": "error",
  "errors": {
    "description": "Description must be a string."
  }
}
```

## Test 5 — Description shorter than 10 characters (expect 400)
- **Method/URL:** `POST http://127.0.0.1:5000/api/classify`
- **Header:** `Content-Type: application/json`
- **Body (raw JSON):**
```json
{
  "description": "  short  "
}
```
- **Expected status:** `400 BAD REQUEST`
- **Expected response:**
```json
{
  "status": "error",
  "errors": {
    "description": "Description must be at least 10 characters long."
  }
}
```

## Test 6 — Non-JSON request (expect 415)
- **Method/URL:** `POST http://127.0.0.1:5000/api/classify`
- **Header:** `Content-Type: text/plain` (do NOT use `application/json`)
- **Body (raw Text):**
```
not json
```
- **Expected status:** `415 UNSUPPORTED MEDIA TYPE`
- **Expected response:**
```json
{
  "status": "error",
  "errors": {
    "description": "Request body must be JSON."
  }
}
```

## How to capture actual Postman screenshots
1. Run the Flask app locally (`python app.py`).
2. For each test, send the request in Postman.
3. Make sure the screenshot clearly shows: request method + URL, Body/Headers tab (so the JSON/text is visible), response status code, and response body.
4. Use Windows Snipping Tool / macOS screenshot / `Print Screen` to capture. Save files like `test1_electronics.png`, ..., `test6_nonjson.png`.
5. Paste the screenshots into a PDF (e.g., Word/Google Docs -> Export as PDF) along with the notebook results.
