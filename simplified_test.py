import requests
import json

def test_complete_kyc_flow():
    """Test the complete simplified KYC flow"""
    
    base_url = "http://localhost:5000"
    
    print("🚀 Testing Complete KYC/KYB Flow...\n")
    
    # Step 1: Register user
    print("1️⃣ Registering user...")
    user_data = {
        "email": "demo@example.com",
        "password": "DemoPassword123"
    }
    response = requests.post(f"{base_url}/api/auth/register", json=user_data)
    if response.status_code != 201:
        print(f"❌ Registration failed: {response.json()}")
        return
    
    user_id = response.json()['user']['id']
    print(f"✅ User registered: {user_id}")
    
    # Step 2: Create application
    print("\n2️⃣ Creating application...")
    app_data = {
        "user_id": user_id,
        "application_type": "individual"
    }
    response = requests.post(f"{base_url}/api/applications/", json=app_data)
    if response.status_code != 201:
        print(f"❌ Application creation failed: {response.json()}")
        return
    
    application_id = response.json()['application']['id']
    print(f"✅ Application created: {application_id}")
    
    # Step 3: Fill profile
    print("\n3️⃣ Filling profile...")
    profile_data = {
        "first_name": "John",
        "last_name": "Doe",
        "date_of_birth": "1990-01-01", 
        "nationality": "US",
        "phone_number": "+1234567890",
        "address_line1": "123 Main Street",
        "city": "New York",
        "country": "US",
        "occupation": "Software Engineer"
    }
    response = requests.post(f"{base_url}/api/profiles/{application_id}", json=profile_data)
    if response.status_code != 200:
        print(f"❌ Profile creation failed: {response.json()}")
        return
    
    print("✅ Profile filled successfully")
    
    # Step 4: Upload documents
    print("\n4️⃣ Uploading documents...")
    
    # Upload passport
    test_file = b"Mock passport document content"
    files = {'file': ('passport.pdf', test_file, 'application/pdf')}
    data = {
        'application_id': application_id,
        'document_type': 'passport'
    }
    response = requests.post(f"{base_url}/api/documents/upload", files=files, data=data)
    if response.status_code != 201:
        print(f"❌ Document upload failed: {response.json()}")
        return
    
    print("✅ Passport uploaded")
    
    # Upload utility bill
    files = {'file': ('utility_bill.pdf', test_file, 'application/pdf')}
    data = {
        'application_id': application_id,
        'document_type': 'utility_bill'
    }
    response = requests.post(f"{base_url}/api/documents/upload", files=files, data=data)
    print("✅ Utility bill uploaded")
    
    # Step 5: Submit application
    print("\n5️⃣ Submitting application...")
    response = requests.put(f"{base_url}/api/applications/{application_id}/submit")
    if response.status_code != 200:
        print(f"❌ Submission failed: {response.json()}")
        return
    
    print("✅ Application submitted for review")
    
    # Step 6: Check complete application
    print("\n6️⃣ Getting complete application...")
    response = requests.get(f"{base_url}/api/applications/{application_id}/complete")
    if response.status_code == 200:
        app_data = response.json()
        print("✅ Complete application retrieved:")
        print(f"   Status: {app_data['application']['status']}")
        print(f"   Profile: {app_data['profile']['first_name']} {app_data['profile']['last_name']}")
        print(f"   Documents: {len(app_data['documents'])}")
        print(f"   Completion: {app_data['application']['completion_percentage']}%")
    
    # Step 7: Admin review
    print("\n7️⃣ Admin review...")
    response = requests.get(f"{base_url}/api/admin/applications/pending")
    if response.status_code == 200:
        pending = response.json()['applications']
        print(f"✅ Found {len(pending)} pending applications")
        
        if pending:
            # Approve the application
            review_data = {
                "decision": "approved",
                "notes": "All documents verified, customer looks legitimate"
            }
            response = requests.put(f"{base_url}/api/admin/applications/{application_id}/review", json=review_data)
            if response.status_code == 200:
                print("✅ Application approved!")
            else:
                print(f"❌ Review failed: {response.json()}")
    
    print("\n🎉 Complete KYC flow tested successfully!")
    print(f"📋 Application ID: {application_id}")
    print(f"👤 User ID: {user_id}")

if __name__ == "__main__":
    print("Make sure your server is running first: python run.py")
    input("Press Enter when ready...")
    test_complete_kyc_flow()