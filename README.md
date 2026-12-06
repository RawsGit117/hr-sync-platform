# HR Sync Platform – Time & Absence Reconciliation
An end-to-end data engineering and analytics prototype that synchronizes **project time-tracking** with **employee absence management**. Built to automatically detect compliance conflicts (e.g., logging project hours during approved vacation) and calculate real-time overtime KPIs.

---
## Key Features

* **REST API Simulation (`FastAPI`):** Simulates two decoupled HR microservices providing employee time logs and vacation requests.
* **Automated ETL Pipeline (`Pandas` & `SQLite`):** Extracts data from both endpoints, reconciles records by `user_id` and `date`, adjusts weekly target hours for approved leave, and persists clean tables into SQLite.
* **Conflict Detection:** Flags overlapping entries where project hours were logged on approved vacation days while ignoring pending requests.
* **Interactive Management Dashboard (`Streamlit`):** Provides KPI cards, project workload charts, employee filters, and conflict alerts.
* **Software Engineering Best Practices:** Modular code structure with type hints, automated unit testing (`pytest`), CI/CD via GitHub Actions, and Docker containerization.

---
## Quickstart (Local Setup)

### 1. Clone the repository & install dependencies
```bash
git clone https://github.com
cd hr-sync-platform
pip install -r requirements.txt
```

### 2. Start the Mock APIs (Terminal 1)
```bash
uvicorn src.mock_api:app --reload
```

### 3. Run the ETL Pipeline (Terminal 2)
```bash
python src/pipeline.py
```

### 4. Launch the Streamlit Dashboard
```bash
streamlit run src/app.py
```

---
## Run with Docker

```bash
docker build -t hr-sync-platform .
docker run -p 8501:8501 hr-sync-platform
```
Then open `http://localhost:8501` in your browser.

---
## Running Tests

```bash
python -m pytest -v
```
