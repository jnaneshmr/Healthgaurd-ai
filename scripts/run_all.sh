#!/usr/bin/env bash
# ==============================================================================
# HealthGuard AI: Automated Pipeline Execution Script
# Runs data preparation, model training, curve generation, audits, and test suite.
# ==============================================================================

set -e # Exit immediately on error

echo "===================================================================="
echo "🏥 HEALTHGUARD AI: AUTOMATED END-TO-END PIPELINE"
echo "===================================================================="

# Determine Python command
if command -v python3 &>/dev/null; then
    PYTHON_CMD="python3"
elif command -v python &>/dev/null; then
    PYTHON_CMD="python"
elif [ -f "C:/Users/DELL/AppData/Local/Programs/Python/Python312/python.exe" ]; then
    PYTHON_CMD="C:/Users/DELL/AppData/Local/Programs/Python/Python312/python.exe"
else
    echo "❌ Error: Python not found on PATH."
    exit 1
fi

echo "Using Python executable: $PYTHON_CMD"
$PYTHON_CMD --version

echo ""
echo "--------------------------------------------------------------------"
echo "Step 1: Ingesting Datasets & Preparing Leak-Free Splits"
echo "--------------------------------------------------------------------"
$PYTHON_CMD -m scripts.download_data
$PYTHON_CMD -m ml.cardio.prepare_data
$PYTHON_CMD -m ml.diabetes.prepare_data

echo ""
echo "--------------------------------------------------------------------"
echo "Step 2: Training & Benchmarking Candidate ML Architectures"
echo "--------------------------------------------------------------------"
$PYTHON_CMD -m ml.cardio.train
$PYTHON_CMD -m ml.diabetes.train

echo ""
echo "--------------------------------------------------------------------"
echo "Step 3: Generating Diagnostic Curves (ROC, PR, Calibration)"
echo "--------------------------------------------------------------------"
$PYTHON_CMD -m scripts.generate_curves

echo ""
echo "--------------------------------------------------------------------"
echo "Step 4: Running Leakage & Metric Verification Audits"
echo "--------------------------------------------------------------------"
$PYTHON_CMD -m scripts.verify_integrity

echo ""
echo "--------------------------------------------------------------------"
echo "Step 5: Executing Pytest Test Suite (35 Unit & API Tests)"
echo "--------------------------------------------------------------------"
$PYTHON_CMD -m pytest -v

echo ""
echo "===================================================================="
echo "✅ ALL STAGES COMPLETED SUCCESSFULLY!"
echo "===================================================================="
echo ""
echo "To start the FastAPI REST Backend, run:"
echo "    $PYTHON_CMD -m uvicorn backend.app.main:app --reload --port 8000"
echo ""
echo "To launch the Streamlit Clinical Dashboard, run:"
echo "    $PYTHON_CMD -m streamlit run frontend/streamlit_app.py"
echo ""
