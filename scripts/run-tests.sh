#!/bin/bash
# Test runner script

set -e

echo "🧪 Running User Management API Tests..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Parse command line arguments
COVERAGE=false
CLEANUP=true
VERBOSE=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --coverage)
            COVERAGE=true
            shift
            ;;
        --no-cleanup)
            CLEANUP=false
            shift
            ;;
        --verbose|-v)
            VERBOSE=true
            shift
            ;;
        --help|-h)
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  --coverage     Run tests with coverage report"
            echo "  --no-cleanup   Don't clean up test containers after running"
            echo "  --verbose, -v  Verbose output"
            echo "  --help, -h     Show this help message"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            echo "Use --help for usage information"
            exit 1
            ;;
    esac
done

# Clean up any existing test containers
if [ "$CLEANUP" = true ]; then
    echo "🧹 Cleaning up existing test containers..."
    docker-compose -f docker-compose.yml -f docker-compose.test.yml down -v --remove-orphans 2>/dev/null || true
fi

# Start test database
echo "🗄️  Starting test database..."
docker-compose -f docker-compose.yml -f docker-compose.test.yml up -d postgres-test

# Wait for database to be ready
echo "⏳ Waiting for test database to be ready..."
timeout 30 bash -c 'until docker-compose -f docker-compose.yml -f docker-compose.test.yml exec postgres-test pg_isready -U postgres -d user_management_test; do sleep 1; done'

# Run tests
if [ "$COVERAGE" = true ]; then
    echo "📊 Running tests with coverage..."
    if [ "$VERBOSE" = true ]; then
        docker-compose -f docker-compose.yml -f docker-compose.test.yml run --rm test-coverage
    else
        docker-compose -f docker-compose.yml -f docker-compose.test.yml run --rm test-coverage 2>/dev/null
    fi
    
    echo "📈 Coverage report generated in htmlcov/ directory"
    echo "   Open htmlcov/index.html in your browser to view the report"
else
    echo "🧪 Running tests..."
    if [ "$VERBOSE" = true ]; then
        docker-compose -f docker-compose.yml -f docker-compose.test.yml run --rm test
    else
        docker-compose -f docker-compose.yml -f docker-compose.test.yml run --rm test 2>/dev/null
    fi
fi

# Get test results
TEST_EXIT_CODE=$?

# Clean up if requested
if [ "$CLEANUP" = true ]; then
    echo "🧹 Cleaning up test containers..."
    docker-compose -f docker-compose.yml -f docker-compose.test.yml down -v --remove-orphans
fi

# Report results
if [ $TEST_EXIT_CODE -eq 0 ]; then
    echo "✅ All tests passed!"
else
    echo "❌ Some tests failed!"
    exit $TEST_EXIT_CODE
fi