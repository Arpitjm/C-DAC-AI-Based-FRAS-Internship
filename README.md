AI-Based FRAS (Face Recognition Attendance System)
📌 Project Overview

AI-Based FRAS (Face Recognition Attendance System) is a smart attendance system that uses Face Recognition technology to automatically detect and mark student attendance. The system uses Python, OpenCV, Face Recognition Library, and Firebase Realtime Database. This project eliminates manual attendance and ensures accuracy.

🚀 Features

Face detection using OpenCV

Face encoding & recognition

Automatic attendance marking

Firebase database integration

Organized student face storage

Pre-encoded face data using face_encodings.pkl

🏗️ Project Structure

AI-System Firebase/
1. add_students_to_db.py
2. attendance_marker.py
3. face_encodings.pkl
4. known_faces/
│ 4.1 DAC/
│ 4.2 DBDA/
│ 4.3 DITIS/
│ 4.4 ESD/

⚙️ Requirements

Python 3.8+

Webcam

Firebase Project

Install dependencies:
pip install opencv-python face-recognition firebase-admin numpy

🔑 Firebase Setup

Create a Firebase project.

Generate Service Account Key.


Place it in project root folder.



▶️ How to Run
Add Students

python add_students_to_db.py

Start Attendance System

python attendance_marker.py

👤 Author

Arpit J. Muntode
WBL Aug 2025 Batch

📄 License

Developed for educational purposes under WBL Program
