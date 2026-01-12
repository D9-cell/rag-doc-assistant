#!/bin/bash

# Canonical RAG Service Testing Script
# Usage: ./scripts/testing/run_all_tests.sh [--quick|--background|--full]
#
# Flags:
#   --quick      : Assume service is already running (fastest)
#   --background : Run tests in background mode
#   --full       : Full test suite with service startup (default)

set -e

# Parse arguments
MODE="full"
BACKGROUND=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --quick)
            MODE="quick"
            shift
            ;;
        --background)
            BACKGROUND=true
            shift
            ;;
        --full)
            MODE="full"
            shift
            ;;
        *)
            echo "Unknown option: $1"
            echo "Usage: $0 [--quick|--background|--full]"
            exit 1
            ;;
    esac
done

echo "=================================================================================="
echo "🚀 RAG SERVICE TESTING - MODE: $MODE"
if [ "$BACKGROUND" = true ]; then
    echo "   Background mode enabled"
fi
echo "=================================================================================="
echo ""

# Configuration
export DB_HOST=localhost
export DB_PORT=3306
export DB_USER=deepon
export DB_PASSWORD=Pass123
export DB_NAME=library_db
export PYTHONPATH=$PWD

echo "📋 Configuration:"
echo "   DB_HOST: $DB_HOST"
echo "   DB_PORT: $DB_PORT"
echo "   DB_USER: $DB_USER"
echo "   DB_NAME: $DB_NAME"
echo "   REPORT_FILE: reports/test_execution_report.md"
echo ""

# Function to check if service is ready
check_service_ready() {
    local max_attempts=30
    local attempt=1

    echo "⏳ Waiting for RAG service to be ready..."

    while [ $attempt -le $max_attempts ]; do
        if curl -s -f http://localhost:8001/health > /dev/null 2>&1 && \
           curl -s -f http://localhost:8001/ready > /dev/null 2>&1; then
            echo "✅ RAG service is ready!"
            return 0
        fi

        if [ $((attempt % 5)) -eq 0 ]; then
            echo "   Attempt $attempt/$max_attempts: Service not ready yet..."
        fi
        sleep 2
        ((attempt++))
    done

    echo "❌ RAG service failed to start within 60 seconds"
    return 1
}

# Function to cleanup background processes
cleanup() {
    echo ""
    echo "🧹 Cleaning up..."
    pkill -f "uv run python app/main.py" || true
    echo "✅ Cleanup complete"
}

# Set trap to cleanup on script exit (only if not background mode)
if [ "$BACKGROUND" = false ]; then
    trap cleanup EXIT
fi

# Quick mode: Assume service is running
if [ "$MODE" = "quick" ]; then
    echo "🔍 Checking if RAG service is running..."
    if ! curl -s -f http://localhost:8001/health > /dev/null 2>&1; then
        echo "❌ RAG service is not running on http://localhost:8001"
        echo "💡 Start it first with: PYTHONPATH=\$PWD uv run python app/main.py"
        exit 1
    fi
    echo "✅ RAG service is running"
    echo ""
fi

# Full/Background mode: Start service if needed
if [ "$MODE" = "full" ] || [ "$MODE" = "background" ]; then
    echo "=================================================================================="
    echo "🚀 STARTING RAG SERVICE"
    echo "=================================================================================="
    echo ""

    # Kill any existing service
    pkill -f "uv run python app/main.py" || true
    sleep 2

    # Start service in background
    echo "Starting RAG service..."
    PYTHONPATH=$PWD uv run python app/main.py > /dev/null 2>&1 &
    SERVICE_PID=$!

    echo "Service started with PID: $SERVICE_PID"

    # Wait for service to be ready
    if ! check_service_ready; then
        echo "❌ Failed to start RAG service"
        exit 1
    fi

    echo ""
fi

echo "=================================================================================="
echo "📊 STEP 1: Verify Data-Driven Question Generation"
echo "=================================================================================="
echo ""

PYTHONPATH=$PWD uv run python rag_tests/verify_data_driven.py

echo ""
echo "=================================================================================="
echo "🧪 STEP 2: Run Complete Test Suite"
echo "=================================================================================="
echo ""

# Run the test suite
PYTHONPATH=$PWD uv run python rag_tests/runner.py
TEST_EXIT_CODE=$?

echo ""
echo "=================================================================================="
echo "📄 STEP 3: Test Results Report"
echo "=================================================================================="
echo ""

# Show the report
if [ -f "reports/test_execution_report.md" ]; then
    cat reports/test_execution_report.md
else
    echo "❌ Test report not found at reports/test_execution_report.md"
    TEST_EXIT_CODE=1
fi

echo ""
echo "=================================================================================="
echo "🏁 TESTING COMPLETE"
echo "=================================================================================="
echo ""

if [ $TEST_EXIT_CODE -eq 0 ]; then
    echo "✅ ALL TESTS PASSED"
    if [ "$MODE" = "full" ]; then
        echo "🎉 RAG service is working correctly!"
    fi
else
    echo "❌ SOME TESTS FAILED"
    echo "📋 Check the report above for details"
fi

echo ""
echo "=================================================================================="

# In background mode, don't cleanup automatically
if [ "$BACKGROUND" = true ]; then
    echo "ℹ️  Background mode: Service is still running (PID: $SERVICE_PID)"
    echo "   Manual cleanup: pkill -f 'uv run python app/main.py'"
fi

# Exit with test result code
exit $TEST_EXIT_CODE