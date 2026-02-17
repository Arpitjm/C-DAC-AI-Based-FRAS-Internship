import firebase_admin
from firebase_admin import credentials, firestore
import cv2
import face_recognition
import numpy as np
import os
from datetime import datetime, time
import pickle

# --- Configuration ---
SERVICE_ACCOUNT_KEY_PATH = 'serviceAccountKey.json'
KNOWN_FACES_DIR = 'known_faces'
ENCODINGS_CACHE_FILE = 'face_encodings.pkl'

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

# --- Face Recognition Setup with Course Awareness ---
def load_and_cache_faces():
    print("Loading known faces from subdirectories...")
    
    try:
        with open(ENCODINGS_CACHE_FILE, 'rb') as f:
            cached_data = pickle.load(f)
            known_face_encodings = cached_data['encodings']
            known_face_prns = cached_data['prns']
            encoded_filenames = set(cached_data['filenames'])
        print(f"Loaded {len(known_face_prns)} encodings from cache.")
    except (FileNotFoundError, EOFError):
        known_face_encodings = []
        known_face_prns = []
        encoded_filenames = set()
        print("No cache found. Processing all images...")

    # Walk through the directory to find subfolders (Courses)
    for course_name in os.listdir(KNOWN_FACES_DIR):
        course_path = os.path.join(KNOWN_FACES_DIR, course_name)
        
        if not os.path.isdir(course_path):
            continue

        print(f"Checking course folder: {course_name}")
        for filename in os.listdir(course_path):
            if filename.endswith(('.jpg', '.png', '.jpeg')) and filename not in encoded_filenames:
                try:
                    # Parse filename: firstname_lastname_prn.jpg
                    parts = os.path.splitext(filename)[0].split('_')
                    if len(parts) < 2:
                        continue
                    
                    prn = parts[-1]
                    name = " ".join(parts[:-1]).title()
                    
                    # Ensure student exists in Firestore with correct course
                    student_ref = db.collection('students').document(prn)
                    if not student_ref.get().exists:
                        student_ref.set({
                            'prn': prn,
                            'name': name,
                            'course': course_name, # Course from folder name
                            'averageAttendance': 0
                        })
                        print(f"Added new student {name} to course {course_name}")

                    # Encode face
                    image_path = os.path.join(course_path, filename)
                    image = face_recognition.load_image_file(image_path)
                    encodings = face_recognition.face_encodings(image)
                    
                    if encodings:
                        known_face_encodings.append(encodings[0])
                        known_face_prns.append(prn)
                        encoded_filenames.add(filename)
                        print(f"Encoded {name} from {course_name}")
                except Exception as e:
                    print(f"Error processing {filename}: {e}")

    # Update cache
    with open(ENCODINGS_CACHE_FILE, 'wb') as f:
        pickle.dump({
            'encodings': known_face_encodings,
            'prns': known_face_prns,
            'filenames': list(encoded_filenames)
        }, f)

    return known_face_encodings, known_face_prns

# --- Main Application Logic ---
def mark_attendance_in_firestore(student_id):
    try:
        now = datetime.now()
        today_str = now.strftime('%Y-%m-%d')
        doc_ref = db.collection('attendance').document(f"{student_id}_{today_str}")

        if doc_ref.get().exists:
            return

        # 9:30 AM Cutoff
        late_cutoff = time(9, 30, 0)
        status = 'Present' if now.time() < late_cutoff else 'Late'

        doc_ref.set({
            'studentId': student_id,
            'status': status,
            'timestamp': firestore.SERVER_TIMESTAMP
        })
        print(f"✅ Marked {status} for PRN: {student_id} at {now.strftime('%H:%M:%S')}")
    except Exception as e:
        print(f"Error: {e}")

def start_attendance_system():
    known_face_encodings, known_face_prns = load_and_cache_faces()
    
    if not known_face_encodings:
        print("No faces found. Check your known_faces/ folder structure.")
        return

    video_capture = cv2.VideoCapture(0)
    marked_today = set()

    while True:
        ret, frame = video_capture.read()
        if not ret: break

        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb_small_frame)
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

        for face_encoding in face_encodings:
            matches = face_recognition.compare_faces(known_face_encodings, face_encoding)
            face_distances = face_recognition.face_distance(known_face_encodings, face_encoding)
            best_match_index = np.argmin(face_distances)
            
            if matches[best_match_index]:
                prn = known_face_prns[best_match_index]
                if prn not in marked_today:
                    mark_attendance_in_firestore(prn)
                    marked_today.add(prn)

        cv2.imshow('AttendAI - Attendance System', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'): break

    video_capture.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    start_attendance_system()