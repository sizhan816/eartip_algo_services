import requests
import json

def test_api():
    """Test the API endpoints"""
    base_url = "http://localhost:8000"
    
    print("Testing Essay Data API...")
    
    # Test with a valid ID
    print("\n1. Testing with valid ID (200000):")
    response = requests.post(f"{base_url}/get_sample_essay_by_id", 
                            json={"essay_id": 200000},
                            headers={"Content-Type": "application/json"})
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    
    # Test with an invalid ID
    print("\n2. Testing with invalid ID (999999):")
    response = requests.post(f"{base_url}/get_sample_essay_by_id", 
                            json={"essay_id": 999999},
                            headers={"Content-Type": "application/json"})
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    
    # Test health endpoint
    print("\n3. Testing health endpoint:")
    response = requests.get(f"{base_url}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")

if __name__ == "__main__":
    test_api()