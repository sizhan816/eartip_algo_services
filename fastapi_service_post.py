from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional, Dict
import pandas as pd
import logging
import os
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Essay Data API", description="API to retrieve essay data by ID", version="1.0.0")

# Data models
class EssayData(BaseModel):
    id: int
    title: Optional[str] = None
    content: Optional[str] = None

class EssayRequest(BaseModel):
    essay_id: int

class ApiResponse(BaseModel):
    success: bool
    data: Optional[EssayData] = None
    error: Optional[str] = None

class ErrorDetails(BaseModel):
    success: bool
    error: str
    timestamp: str

# Global variable to store loaded data
essay_data_dict: Dict[str, EssayData] = {}

class EssayDataLoader:
    def __init__(self):
        self.data_loaded = False
        self.load_data()
    
    def load_data(self):
        global essay_data_dict
        try:
            # Paths to Excel files
            zhaibian_path = "zhaibian_full_data.xlsx"
            yanpan_path = "yanpan_full_data.xlsx"
            redian_path = "redian_full_data.xlsx"
            
            # Read all Excel files
            sources = ["zhaibian", "yanpan", "redian"]
            paths = [zhaibian_path, yanpan_path, redian_path]
            
            for source, path in zip(sources, paths):
                # Check if file exists
                if not os.path.exists(path):
                    logger.error(f"File not found: {path}")
                    continue
                
                # Load the Excel file
                df = pd.read_excel(path)
                logger.info(f"Loaded {len(df)} rows from {path}")
                
                # Process the dataframe to create EssayData objects
                for index, row in df.iterrows():
                    # Extract the ID (assuming there's an 'ID' column or similar)
                    # Convert to integer as per requirement
                    row_id = int(row.get('ID', index))  # Default to index if no ID column
                    
                    # Create EssayData object
                    essay_data = EssayData(
                        id=row_id,
                        title=str(row.get('标题', '')) if pd.notna(row.get('标题', '')) else None,
                        content=str(row.get('内容', '')) if pd.notna(row.get('内容', '')) else None
                    )
                    
                    # Store in global dictionary
                    essay_data_dict[row_id] = essay_data
            
            self.data_loaded = True
            logger.info(f"Successfully loaded data from {len(paths)} files. Total records: {len(essay_data_dict)}")
        
        except FileNotFoundError as e:
            logger.error(f"File not found error: {e}")
            raise Exception(f"Required data file not found: {e}")
        
        except pd.errors.EmptyDataError:
            logger.error("One of the Excel files is empty")
            raise Exception("One of the Excel files is empty")
        
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            raise Exception(f"Error loading data: {e}")

# Initialize the data loader
data_loader = EssayDataLoader()

@app.get("/")
def read_root():
    return {"message": "Essay Data API is running", "status": "healthy"}

@app.post("/get_sample_essay_by_id", response_model=ApiResponse)
def get_sample_essay_by_id(request: EssayRequest):
    """
    Get essay data by ID (POST request)
    
    Args:
        request (EssayRequest): Request containing the essay ID
    
    Returns:
        ApiResponse: Response containing success status, essay data or error message
    """
    try:
        if not data_loader.data_loaded:
            return ApiResponse(
                success=False,
                error="Data not loaded properly. Please check server logs."
            )
        
        essay_id = request.essay_id
        
        # Look up the essay by ID
        if essay_id in essay_data_dict:
            return ApiResponse(
                success=True,
                data=essay_data_dict[essay_id]
            )
        else:
            return ApiResponse(
                success=False,
                error=f"No essay found with ID: {essay_id}"
            )
    
    except KeyError as e:
        logger.error(f"Essay ID {essay_id} not found: {str(e)}")
        return ApiResponse(
            success=False,
            error=f"No essay found with ID: {essay_id}"
        )
    except Exception as e:
        logger.error(f"Error retrieving essay with ID {essay_id}: {str(e)}")
        return ApiResponse(
            success=False,
            error=f"An error occurred while retrieving essay: {str(e)}"
        )

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "data_loaded": data_loader.data_loaded,
        "records_count": len(essay_data_dict) if data_loader.data_loaded else 0
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)