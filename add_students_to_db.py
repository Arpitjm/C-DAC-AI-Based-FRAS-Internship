import firebase_admin
from firebase_admin import credentials, firestore
import os

# --- Configuration ---
SERVICE_ACCOUNT_KEY_PATH = 'serviceAccountKey.json'
KNOWN_FACES_DIR = 'known_faces'

# --- Firebase Initialization ---
try:
    cred = credentials.Certificate(SERVICE_ACCOUNT_KEY_PATH)
    if not firebase_admin._apps:
        firebase_admin.initialize_app(cred)
    db = firestore.client()
    print("Successfully connected to Firebase.")
except Exception as e:
    print(f"Error initializing Firebase: {e}")
    exit()

# --- Main Logic ---
def upload_students_to_firestore():
    """
    Scans subdirectories (DAC, DBDA, etc.) and uploads students to Firestore.
    """
    print(f"Scanning subdirectories in '{KNOWN_FACES_DIR}'...")
    
    students_collection = db.collection('students')
    
    # Check if directory exists
    if not os.path.exists(KNOWN_FACES_DIR):
        print(f"Error: {KNOWN_FACES_DIR} directory not found.")
        return

    # Loop through each subfolder (e.g., DAC, DBDA)
    for course_name in os.listdir(KNOWN_FACES_DIR):
        course_path = os.path.join(KNOWN_FACES_DIR, course_name)
        
        # Only process if it's a folder
        if os.path.isdir(course_path):
            print(f"\nProcessing Course: {course_name}")
            
            for filename in os.listdir(course_path):
                if filename.lower().endswith(('.jpg', '.png', '.jpeg')):
                    try:
                        # Parse filename: firstname_lastname_prn
                        parts = os.path.splitext(filename)[0].split('_')
                        if len(parts) < 2:
                            continue
                        
                        prn = parts[-1]
                        name = " ".join(parts[:-1]).title()

                        student_doc_ref = students_collection.document(prn)
                        
                        student_data = {
                            'name': name,
                            'prn': prn,
                            'course': course_name.upper(), # Matches web app (DAC, DBDA)
                            'averageAttendance': 0
                        }
                        
                        # Set data (updates if exists, creates if new)
                        student_doc_ref.set(student_data, merge=True)
                        print(f"✅ Added/Updated: {name} (PRN: {prn}) in {course_name}")

                    except Exception as e:
                        print(f"Error processing {filename}: {e}")
    
    print("\nBatch upload complete.")

if __name__ == "__main__":
    upload_students_to_firestore()