#!/bin/bash
set -e #Exit on Error

echo "1. Starte Mock-API im Hintergrund..."
uvicorn src.mock_api:app --host 127.0.0.1 --port 8000 &

# Kurz warten, bis die API bereit ist
sleep 2

echo "2. Führe ETL-Pipeline aus..."
python src/pipeline.py

echo "3. Starte Streamlit-Dashboard..."
exec streamlit run src/app.py --server.port=8501 --server.address=0.0.0.0
