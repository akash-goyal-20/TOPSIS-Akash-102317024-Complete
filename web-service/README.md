# TOPSIS Web Service — Akash 102317024

A Flask-based web service exposing TOPSIS as both a **UI** and a **REST API**.

---

## Quick Start

```bash
pip install -r requirements.txt
python app.py
# → Open http://localhost:5000
```

---

## REST API Reference

### 1. `POST /api/topsis` → JSON
Upload CSV and get ranked results as JSON.

```bash
curl -X POST http://localhost:5000/api/topsis \
  -F "file=@data.csv" \
  -F "weights=1,1,2,2,1" \
  -F "impacts=+,+,-,+,-"
```

**Response:**
```json
{
  "success": true,
  "columns": ["Fund Name", "P1", ..., "Topsis Score", "Rank"],
  "data": [
    {"Fund Name": "M1", "P1": 0.84, ..., "Topsis Score": 0.256, "Rank": 4},
    ...
  ]
}
```

---

### 2. `POST /api/topsis/download` → CSV file
Same parameters as above, returns result as downloadable CSV.

---

### 3. `POST /api/topsis/json` → JSON (no file upload)
Send data directly as JSON body.

```bash
curl -X POST http://localhost:5000/api/topsis/json \
  -H "Content-Type: application/json" \
  -d '{
    "data": [
      {"Fund Name":"M1","P1":0.84,"P2":0.71,"P3":6.7,"P4":42.1,"P5":12.97},
      {"Fund Name":"M2","P1":0.91,"P2":0.83,"P3":7.0,"P4":31.7,"P5":10.52}
    ],
    "weights": "1,1,2,2,1",
    "impacts": "+,+,-,+,-"
  }'
```

---

## Error Handling

All endpoints return `{"error": "<message>"}` with HTTP 400 on failure.

Common errors:
- Wrong number of weights/impacts vs criteria columns
- Non-numeric values in criteria columns
- Invalid impact characters (must be `+` or `-`)
- Less than 3 columns in CSV

---

## Deploy to Production

**Using Gunicorn:**
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

**Using Docker:**
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt gunicorn
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```
