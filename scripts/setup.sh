#!/bin/bash
# scripts/setup.sh — First-time project setup
set -e

echo "========================================="
echo " Autonomous Legal Intelligence Agent"
echo " First-Time Setup"
echo "========================================="

# Check Python version
python_version=$(python3 --version 2>&1 | cut -d" " -f2 | cut -d"." -f1-2)
echo "Python version: $python_version"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "[1/6] Creating virtual environment..."
    python3 -m venv venv
else
    echo "[1/6] Virtual environment already exists"
fi

# Activate
source venv/bin/activate

# Install dependencies
echo "[2/6] Installing Python dependencies..."
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo "  ✓ Dependencies installed"

# Copy env file
if [ ! -f ".env" ]; then
    echo "[3/6] Creating .env file from template..."
    cp .env.example .env
    echo "  ⚠️  IMPORTANT: Edit .env and fill in your API keys before running"
else
    echo "[3/6] .env file already exists"
fi

# Install poppler for PDF to image conversion
echo "[4/6] Checking system dependencies..."
if command -v apt-get &> /dev/null; then
    sudo apt-get install -y poppler-utils libmagic1 tesseract-ocr -q 2>/dev/null || echo "  ⚠️  Could not install system deps (non-sudo). PDF vision may be limited."
elif command -v brew &> /dev/null; then
    brew install poppler tesseract 2>/dev/null || echo "  ⚠️  Could not install system deps via brew."
else
    echo "  ⚠️  Install poppler-utils manually for PDF vision processing"
fi
echo "  ✓ System dependencies checked"

# Run database migrations
echo "[5/6] Running database migrations..."
echo "  ⚠️  Skipping — run 'alembic upgrade head' after configuring DATABASE_URL_SYNC in .env"

# Milvus collections
echo "[6/6] Milvus collections will be auto-created on first API startup"

echo ""
echo "========================================="
echo " Setup complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo "  1. Edit .env and add all API keys"
echo "  2. Create free accounts: Zilliz Cloud, Neon, Langfuse"
echo "  3. [Optional] Add Datadog API key to .env for full observability"
echo "     Get free 14-day trial at https://app.datadoghq.com"
echo "     Set DD_API_KEY in .env"
echo "  4. Run: alembic upgrade head"
echo "  5. Run: bash scripts/dev.sh   (starts Datadog agent via docker-compose if DD_API_KEY set)"
echo "  6. Demo only (no setup needed): streamlit run design.py"
echo ""
