import sys
import os

# Set database URL to local SQLite database for isolated unit/integration testing
os.environ["DATABASE_URL"] = "sqlite:///./test_rbac.db"

# Add app to python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi.testclient import TestClient
from app.main import app
from app.db.database import SessionLocal
from app.models.patient import Patient

client = TestClient(app)

def get_tokens():
    # Login as admin
    res = client.post("/api/v1/auth/login", json={"username": "admin", "password": "admin"})
    admin_token = res.json()["access_token"]
    
    # Login as doctor
    res = client.post("/api/v1/auth/login", json={"username": "doctor", "password": "1234"})
    doctor_token = res.json()["access_token"]
    
    # Login as nurse
    res = client.post("/api/v1/auth/login", json={"username": "nurse", "password": "1234"})
    nurse_token = res.json()["access_token"]
    
    return admin_token, doctor_token, nurse_token

def test_rbac():
    print("[Test] Starting RBAC Security Verification...")
    
    admin_tok, doc_tok, nurse_tok = get_tokens()
    
    # Ensure we have a patient in the database to test against
    db = SessionLocal()
    patient = db.query(Patient).first()
    patient_id = patient.id if patient else 1
    db.close()
    
    headers_anon = {}
    headers_admin = {"Authorization": f"Bearer {admin_tok}"}
    headers_doctor = {"Authorization": f"Bearer {doc_tok}"}
    headers_nurse = {"Authorization": f"Bearer {nurse_tok}"}
    
    test_cases = [
        # --- PATIENT DIRECTORY READ ACCESS ---
        {
            "name": "Anonymous cannot list patients",
            "method": "GET",
            "url": "/api/v1/patients",
            "headers": headers_anon,
            "json": None,
            "expected_status": 401
        },
        {
            "name": "Nurse can list patients",
            "method": "GET",
            "url": "/api/v1/patients",
            "headers": headers_nurse,
            "json": None,
            "expected_status": 200
        },
        {
            "name": "Doctor can list patients",
            "method": "GET",
            "url": "/api/v1/patients",
            "headers": headers_doctor,
            "json": None,
            "expected_status": 200
        },
        
        # --- PATIENT CREATION ACCESS ---
        {
            "name": "Nurse cannot create patient profile",
            "method": "POST",
            "url": "/api/v1/patients",
            "headers": headers_nurse,
            "json": {"first_name": "Test", "last_name": "Patient", "date_of_birth": "1990-01-01", "gender": "male"},
            "expected_status": 403
        },
        {
            "name": "Doctor can create patient profile",
            "method": "POST",
            "url": "/api/v1/patients",
            "headers": headers_doctor,
            "json": {"first_name": "Test", "last_name": "Patient", "date_of_birth": "1990-01-01", "gender": "male"},
            "expected_status": 200
        },
        
        # --- MEDICATION ACCESS ---
        {
            "name": "Nurse cannot add medication",
            "method": "POST",
            "url": f"/api/v1/patients/{patient_id}/medications",
            "headers": headers_nurse,
            "json": {"name": "aspirin", "dosage": "100mg", "frequency": "once daily"},
            "expected_status": 403
        },
        {
            "name": "Doctor can add medication",
            "method": "POST",
            "url": f"/api/v1/patients/{patient_id}/medications",
            "headers": headers_doctor,
            "json": {"name": "aspirin", "dosage": "100mg", "frequency": "once daily"},
            "expected_status": 200
        },
        
        # --- CONDITION ACCESS ---
        {
            "name": "Nurse cannot add condition",
            "method": "POST",
            "url": f"/api/v1/patients/{patient_id}/conditions",
            "headers": headers_nurse,
            "json": {"name": "Hypertension", "notes": "Mild high blood pressure"},
            "expected_status": 403
        },
        {
            "name": "Doctor can add condition",
            "method": "POST",
            "url": f"/api/v1/patients/{patient_id}/conditions",
            "headers": headers_doctor,
            "json": {"name": "Hypertension", "notes": "Mild high blood pressure"},
            "expected_status": 200
        },
        
        # --- USER MANAGEMENT ACCESS ---
        {
            "name": "Doctor cannot list users",
            "method": "GET",
            "url": "/api/v1/users",
            "headers": headers_doctor,
            "json": None,
            "expected_status": 403
        },
        {
            "name": "Nurse cannot list users",
            "method": "GET",
            "url": "/api/v1/users",
            "headers": headers_nurse,
            "json": None,
            "expected_status": 403
        },
        {
            "name": "Admin can list users",
            "method": "GET",
            "url": "/api/v1/users",
            "headers": headers_admin,
            "json": None,
            "expected_status": 200
        }
    ]
    
    failures = 0
    for tc in test_cases:
        method = tc["method"]
        url = tc["url"]
        headers = tc["headers"]
        data = tc["json"]
        expected = tc["expected_status"]
        name = tc["name"]
        
        if method == "GET":
            response = client.get(url, headers=headers)
        elif method == "POST":
            response = client.post(url, headers=headers, json=data)
            
        status = response.status_code
        if status == expected:
            print(f"  [PASS] {name} (Status: {status})")
        else:
            print(f"  [FAIL] {name} (Expected: {expected}, Got: {status})")
            print(f"         Response Detail: {response.text}")
            failures += 1
            
    print(f"\n[Test Complete] Verified {len(test_cases)} endpoints. Failures: {failures}")
    
    # Clean up test database file
    if os.path.exists("./test_rbac.db"):
        try:
            from app.db.database import engine
            engine.dispose()
            os.remove("./test_rbac.db")
            print("[Test DB] test_rbac.db cleaned up successfully.")
        except Exception as e:
            print(f"[Test DB] Failed to clean up database file: {e}")
            
    if failures > 0:
        sys.exit(1)

if __name__ == "__main__":
    test_rbac()
