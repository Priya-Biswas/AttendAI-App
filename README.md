
# AttendAI – AI-Powered Attendance Management System

AttendAI is an intelligent attendance management application that uses facial recognition, speaker recognition, and real-time liveness verification to simplify classroom attendance.

The system provides separate student and teacher portals with an interactive, user-friendly interface.

## Key Features

### Teacher Portal
- Teacher authentication and dashboard
- Subject creation and management
- Student enrollment through QR codes and subject codes
- Attendance using individual or group photographs
- Real-time camera-based attendance
- Voice-based attendance
- Multiple student recognition
- Unknown face detection and registration guidance
- Duplicate face handling within an attendance session
- Attendance review and confirmation
- Attendance history and records

### Student Portal
- Face-based login and registration
- Real-time liveness verification
- Random blink and head movement challenges
- Single-face verification
- Face identity continuity checks
- Verification timeout and retry mechanism
- Voice profile registration
- Subject enrollment
- Personal attendance dashboard

### User Interface
- Light and dark themes
- Custom AttendAI branding
- Circular live camera preview
- Consistent navigation
- Interactive attendance reports

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Web application interface |
| Streamlit-WebRTC | Real-time video streaming |
| dlib | Face detection and recognition |
| NumPy | Numerical computation |
| Pandas | Attendance data processing |
| PyTorch | Deep learning support |
| Resemblyzer | Speaker recognition |
| Librosa | Audio processing |
| Supabase | Database and backend services |
| bcrypt | Password hashing |
| Segno | QR code generation |
| Pillow | Image processing |
| PyAV | Video frame processing |

## System Architecture

The application consists of four major components:

1. User interface and authentication
2. Face recognition and liveness verification pipeline
3. Voice recognition pipeline
4. Supabase database and attendance management

## How It Works

### Face Recognition

- Capture or upload an image.
- Detect faces using dlib.
- Extract facial embeddings.
- Compare embeddings with registered student profiles.
- Identify matching students using Euclidean distance.
- Flag unmatched faces for teacher review.
- Confirm and save attendance records.

### Voice Recognition

- Register student voice profiles.
- Record classroom audio.
- Extract speaker embeddings using Resemblyzer.
- Compare recorded voices with enrolled student profiles.
- Generate attendance results for teacher confirmation.

### Liveness Verification

- Start the student's live camera.
- Detect a single face.
- Generate a random blink or head movement challenge.
- Monitor facial landmarks and identity consistency.
- Request a fresh verified frame before authentication.
- Reset verification when the face disappears or changes.

This provides basic protection against static photograph attacks.

## Project Structure

    AttendAI/
    ├── assets/
    │   └── favicon.png
    ├── src/
    │   ├── components/
    │   ├── database/
    │   ├── pipelines/
    │   │   ├── face_pipeline.py
    │   │   ├── voice_pipeline.py
    │   │   └── liveness_pipeline.py
    │   ├── screens/
    │   └── ui/
    ├── app.py
    ├── requirements.txt
    ├── .gitignore
    └── README.md

## Local Installation

### 1. Create a virtual environment

    python -m venv .venv

### 2. Install dependencies

    python -m pip install -r requirements.txt

Run the installation command using the virtual environment's Python interpreter.

### 3. Configure Supabase

Create the following file:

    .streamlit/secrets.toml

Add your Supabase credentials:

    SUPABASE_URL = "your_supabase_url"
    SUPABASE_KEY = "your_supabase_key"

A compatible Supabase database schema is also required.

Never commit actual credentials to GitHub.

### 4. Run the application

    python -m streamlit run app.py

Open the local Streamlit URL in your browser.

## Testing

The application has undergone local functional testing for:

- Registered and unregistered face recognition
- Individual and group photograph attendance
- Multiple student recognition
- Duplicate face handling
- Voice-based attendance
- Student registration and login
- Liveness challenges
- Static photograph rejection
- Verification timeout
- Attendance record management
- Light and dark mode compatibility

## Limitations

- Recognition performance depends on lighting, image quality, camera resolution, and audio quality.
- Similar faces or voices may cause incorrect predictions.
- Liveness verification is a prototype and is not production-grade anti-spoofing technology.
- Voice recognition does not provide complete protection against recorded or synthetic audio.
- Cloud deployment requires additional compatibility testing.
- Biometric data requires appropriate consent, access controls, and secure storage.

## Future Improvements

- Advanced anti-spoofing detection
- Voice replay attack detection
- Improved recognition accuracy
- Attendance analytics and visualization
- Attendance report export
- Improved mobile responsiveness
- Role-based database security
- Enhanced cloud deployment and scalability

## Project Attribution

AttendAI is an extended and customized version of the AI Attendance Project originally developed by Apna College.

Original repository:
https://github.com/shradha-khapra/ai-attendance-project-app

### My Enhancements

- AttendAI branding and interface redesign
- Custom light and dark themes
- Real-time student liveness verification
- Random blink and head movement challenges
- Continuous face identity monitoring
- Fresh-frame verification before authentication
- Unknown face detection and registration guidance
- Camera interface customization
- Improved navigation and usability
- Local functionality testing

## Developer

**Priya Biswas**

B.Tech – Computer Science and Engineering

Interests: Artificial Intelligence, Machine Learning, Deep Learning, and AI Application Development.

## Project Status

Local prototype developed and functionally tested.

Cloud deployment and further security validation are pending.
