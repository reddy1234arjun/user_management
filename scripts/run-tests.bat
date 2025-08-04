@echo off
REM Test runner script for Windows

setlocal enabledelayedexpansion

echo 🧪 Running User Management API Tests...

REM Parse command line arguments
set COVERAGE=false
set CLEANUP=true
set VERBOSE=false

:parse_args
if "%~1"=="" goto end_parse
if "%~1"=="--coverage" (
    set COVERAGE=true
    shift
    goto parse_args
)
if "%~1"=="--no-cleanup" (
    set CLEANUP=false
    shift
    goto parse_args
)
if "%~1"=="--verbose" (
    set VERBOSE=true
    shift
    goto parse_args
)
if "%~1"=="-v" (
    set VERBOSE=true
    shift
    goto parse_args
)
if "%~1"=="--help" goto show_help
if "%~1"=="-h" goto show_help

echo Unknown option: %~1
echo Use --help for usage information
exit /b 1

:show_help
echo Usage: %0 [OPTIONS]
echo.
echo Options:
echo   --coverage     Run tests with coverage report
echo   --no-cleanup   Don't clean up test containers after running
echo   --verbose, -v  Verbose output
echo   --help, -h     Show this help message
exit /b 0

:end_parse

REM Clean up any existing test containers
if "%CLEANUP%"=="true" (
    echo 🧹 Cleaning up existing test containers...
    docker-compose -f docker-compose.yml -f docker-compose.test.yml down -v --remove-orphans 2>nul
)

REM Start test database
echo 🗄️  Starting test database...
docker-compose -f docker-compose.yml -f docker-compose.test.yml up -d postgres-test

REM Wait for database to be ready
echo ⏳ Waiting for test database to be ready...
timeout /t 30 /nobreak > nul

REM Run tests
if "%COVERAGE%"=="true" (
    echo 📊 Running tests with coverage...
    docker-compose -f docker-compose.yml -f docker-compose.test.yml run --rm test-coverage
    
    echo 📈 Coverage report generated in htmlcov/ directory
    echo    Open htmlcov/index.html in your browser to view the report
) else (
    echo 🧪 Running tests...
    docker-compose -f docker-compose.yml -f docker-compose.test.yml run --rm test
)

REM Store test results
set TEST_EXIT_CODE=%errorlevel%

REM Clean up if requested
if "%CLEANUP%"=="true" (
    echo 🧹 Cleaning up test containers...
    docker-compose -f docker-compose.yml -f docker-compose.test.yml down -v --remove-orphans
)

REM Report results
if %TEST_EXIT_CODE% equ 0 (
    echo ✅ All tests passed!
) else (
    echo ❌ Some tests failed!
    exit /b %TEST_EXIT_CODE%
)

pause