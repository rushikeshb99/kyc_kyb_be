import requests
import json

def test_api():
    """Test basic API functionality"""
    
    base_url = "http://localhost:5000"
    
    print("🧪 Testing KYC/KYB API...")
    
    # Test 1: Health check
    try:
        response = requests.get(f"{base_url}/")
        print(f"✅ Health check: {response.status_code} - {response.json()}")
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return
    
    # Test 2: Register user
    try:
        user_data = {
            "email": "test@example.com",
            "password": "TestPassword123"
        }
        response = requests.post(f"{base_url}/api/auth/register", json=user_data)
        print(f"✅ Register user: {response.status_code}")
        
        if response.status_code == 201:
            user_info = response.json()
            user_id = user_info['user']['id']
            print(f"   Created user ID: {user_id}")
            
            # Test 3: Create application
            app_data = {
                "user_id": user_id,
                "application_type": "individual"
            }
            response = requests.post(f"{base_url}/api/applications/", json=app_data)
            print(f"✅ Create application: {response.status_code}")
            
            if response.status_code == 201:
                app_info = response.json()
                application_id = app_info['application']['id']
                print(f"   Created application ID: {application_id}")
                
                # Test 4: Upload document
                print("\n4. Testing document upload...")
                # Create a dummy file for testing
                test_file_content = b"This is a test document content"
                files = {
                    'file': ('test_passport.pdf', test_file_content, 'application/pdf')
                }
                data = {
                    'application_id': application_id,
                    'document_type': 'passport'
                }
                
                response = requests.post(f"{base_url}/api/documents/upload", 
                                       files=files, data=data)
                print(f"✅ Upload document: {response.status_code}")
                if response.status_code == 201:
                    print(f"   Document uploaded successfully!")
                
                # Test 5: Get application documents
                response = requests.get(f"{base_url}/api/documents/application/{application_id}")
                print(f"✅ Get documents: {response.status_code}")
                if response.status_code == 200:
                    docs = response.json()['documents']
                    print(f"   Found {len(docs)} documents")
            
    except Exception as e:
        print(f"❌ API test failed: {e}")

if __name__ == "__main__":
    print("Make sure your server is running first: python run.py")
    input("Press Enter when server is ready...")
    test_api()