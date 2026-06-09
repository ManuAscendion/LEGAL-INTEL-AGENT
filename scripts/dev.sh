#!/bin/bash
# scripts/dev.sh — Run backend and frontend in development mode
set -e

echo "Starting Legal Intelligence Agent in development mode..."
echo ""
if grep -q "DD_API_KEY=sk" .env 2>/dev/null || (grep -q "^DD_API_KEY=" .env 2>/dev/null && ! grep -q "^DD_API_KEY=$" .env 2>/dev/null); then
    echo "🐶 Datadog API key detected — starting with docker-compose (includes Datadog Agent)"
    docker-compose up -d datadog-agent postgres
    sleep 3
    echo "✓ Datadog Agent started on port 8126 (APM) and 8125 (DogStatsD)"
else
    echo "ℹ️  No Datadog API key in .env — running without Datadog observability"
    echo "   Add DD_API_KEY to .env for full APM + metrics + log correlation"
fi
echo ""

# Check .env exists
if [ ! -f ".env" ]; then
    echo "ERROR: .env file not found. Run scripts/setup.sh first."
    exit 1
fi

# Activate venv if present
if [ -d "venv" ]; then
    source venv/bin/activate
fi

export PYTHONPATH=$(pwd)

# Start FastAPI backend in background
echo "Starting FastAPI backend on http://localhost:8000..."
uvicorn backend.api.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

# Wait for backend to be ready
echo "Waiting for backend..."
for i in {1..15}; do
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo "✓ Backend ready"
        break
    fi
    sleep 1
done

# Start Streamlit frontend
echo "Starting Streamlit frontend on http://localhost:8501..."
streamlit run frontend/app.py --server.port 8501 &
FRONTEND_PID=$!

echo ""
echo "============================="
echo " Running!"
echo "============================="
echo " Backend:  http://localhost:8000"
echo " API Docs: http://localhost:8000/docs"
echo " Frontend: http://localhost:8501"
echo " Demo:     streamlit run design.py"
echo " Datadog:  https://app.datadoghq.com (if DD_API_KEY set)"
echo ""
echo "Press Ctrl+C to stop both services"

# Wait for Ctrl+C and cleanup
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" SIGINT SIGTERM
wait
