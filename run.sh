#!/bin/bash
# ============================================================
# Fuzzy Logic Disease Diagnosis System — Quick Start
# ============================================================

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

echo "🧬 Fuzzy Logic Disease Diagnosis System"
echo "========================================"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required. Please install Python 3.8+"
    exit 1
fi

echo "📦 Installing dependencies..."
pip install -r backend/requirements.txt --quiet

echo ""
echo "✅ Dependencies installed"
echo ""
echo "🚀 Starting server on http://localhost:8000"
echo "   API docs at http://localhost:8000/docs"
echo "   Press Ctrl+C to stop"
echo ""

python3 -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
