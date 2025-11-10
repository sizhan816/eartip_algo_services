import uvicorn
import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def run_server():
    """Run the FastAPI server"""
    print("Starting Essay Data API service...")
    print("Loading data from Excel files...")
    
    # Import the app here to ensure data is loaded
    from fastapi_service_post import app
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=False  # Set to True if you want auto-reload during development
    )

if __name__ == "__main__":
    run_server()