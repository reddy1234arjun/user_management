#!/usr/bin/env python3
"""
Legacy entry point for backward compatibility.
This file ensures 'python app.py' still works after refactoring.
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    """Main entry point that starts the refactored FastAPI application."""
    print("Starting User Management API (Refactored Version)")
    print("=" * 50)
    print("🚀 This is the refactored FastAPI application")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🔍 ReDoc: http://localhost:8000/redoc")
    print("=" * 50)
    
    try:
        import uvicorn
        from app.main import app
        from app.core.config import settings
        
        # Start the FastAPI application
        uvicorn.run(
            "app.main:app",
            host=settings.host,
            port=settings.port,
            reload=settings.app_debug,
            log_level="info"
        )
    except ImportError as e:
        print(f"❌ Error importing required modules: {e}")
        print("💡 Please ensure all dependencies are installed:")
        print("   pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()