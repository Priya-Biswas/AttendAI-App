# AttendAI — AI-Powered Attendance Management System

AttendAI is an AI-powered biometric attendance management system that integrates facial recognition, speaker recognition, and real-time liveness verification to automate and simplify classroom attendance.

The application provides dedicated teacher and student portals, intelligent biometric verification, and centralized attendance management through a cloud-based database.

## Key Features

### Teacher Portal

- Teacher authentication
- Subject creation and management
- Student enrollment using QR codes and subject codes
- Individual and group photograph-based attendance
- Live camera image capture
- Voice-based attendance recognition
- Multiple student recognition
- Unknown face detection
- Duplicate face handling within an attendance session
- Attendance review and confirmation
- Attendance history and record management

### Student Portal

- Face-based authentication and registration
- Real-time liveness verification
- Randomized blink and head movement challenges
- Single-face validation
- Continuous face identity monitoring
- Fresh-frame verification before authentication
- Verification timeout and retry mechanism
- Voice profile enrollment
- Subject enrollment
- Personal attendance dashboard

### User Interface

- Light and dark theme support
- Custom application branding
- Circular live camera interface
- Consistent navigation
- Interactive attendance reports
- Separate teacher and student dashboards

## Technology Stack

| Technology | Application |
|---|---|
| Python | Core application development |
| Streamlit | Interactive web interface |
| Streamlit-WebRTC | Real-time video streaming |
| dlib | Facial detection and feature extraction |
| NumPy | Numerical computation |
| Pandas | Attendance data processing |
| PyTorch | Deep learning support |
| Resemblyzer | Speaker embedding extraction |
| Librosa | Audio processing |
| Supabase | Cloud database and backend services |
| bcrypt | Password hashing |
| Segno | QR code generation |
| Pillow | Image processing |
| PyAV | Real-time video frame processing |

## System Architecture

```text
                    AttendAI
                       |
          +------------+------------+
          |                         |
     Teacher Portal           Student Portal
          |                         |
          +------------+------------+
                       |
             Biometric Processing
                       |
       +---------------+---------------+
       |               |               |
 Face Recognition   Speaker         Liveness
     Pipeline      Recognition     Verification
       |               |               |
       +---------------+---------------+
                       |
              Attendance Management
                       |
               Supabase Database
```

## Core AI Components

### 1. Facial Recognition

The facial recognition pipeline identifies registered students from individual and group images.

Processing workflow:

1. Capture or upload an image.
2. Detect facial regions using dlib.
3. Extract numerical facial embeddings.
4. Compare embeddings using Euclidean distance.
5. Apply a similarity threshold.
6. Identify matching student profiles.
7. Flag unmatched face detections.
8. Generate attendance results for teacher confirmation.

Multiple detections of the same registered student are consolidated within an attendance session.

### 2. Speaker Recognition

The speaker recognition pipeline identifies students through their registered voice profiles.

Processing workflow:

1. Register student voice samples.
2. Capture classroom audio.
3. Process audio signals.
4. Extract speaker embeddings using Resemblyzer.
5. Compare speaker embeddings with registered profiles.
6. Generate attendance results.
7. Review and confirm attendance.

### 3. Real-Time Liveness Verification

The liveness verification pipeline introduces an additional verification layer before student authentication.

Key mechanisms:

- Real-time facial landmark detection
- Randomized blink challenges
- Head movement challenges
- Eye Aspect Ratio (EAR) analysis
- Single-face validation
- Continuous identity consistency checks
- Facial embedding distance comparison
- Fresh-frame confirmation
- Verification timeout
- Automatic verification reset

The verification process is designed to provide basic resistance against static photograph attacks and face-switching attempts.

### 4. Unknown Face Detection

The system identifies face detections that do not match registered student profiles.

Unmatched detections are displayed separately for teacher review, along with registration guidance for new students.

Recognized students can still have their attendance reviewed and confirmed.

## Project Structure

```text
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
```

## Local Installation

### Prerequisites

- Python 3.12
- Webcam
- Microphone
- Supabase account
- Compatible database schema

### 1. Create a virtual environment

```bash
python -m venv .venv
```

### 2. Install dependencies

On Windows:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Configure the database

Create a local configuration file:

```text
.streamlit/secrets.toml
```

Configure the required Supabase environment credentials using your own Supabase project.

A compatible database schema is required.

Actual credentials and private configuration files must be excluded from version control.

### 4. Run the application

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the application using the local URL displayed in the terminal.

## Functional Testing

Local functional testing has covered:

- Registered face recognition
- Unregistered face detection
- Individual photograph attendance
- Group photograph attendance
- Multiple student recognition
- Duplicate face handling
- Voice-based attendance
- Student registration and authentication
- Blink and head movement challenges
- Multiple-face rejection
- Static photograph rejection
- Face identity continuity checks
- Verification timeout
- Attendance record management
- Light and dark theme compatibility

These tests represent functional prototype validation rather than formal biometric accuracy benchmarking.

## Development Contributions

AttendAI is an extended and customized implementation of a biometric attendance management application.

Development contributions include:

- Extended the biometric attendance workflow
- Implemented real-time liveness verification
- Integrated randomized facial movement challenges
- Implemented continuous identity consistency checks
- Added fresh-frame verification before authentication
- Enhanced unknown face detection and reporting
- Customized the camera interaction workflow
- Redesigned the application interface and navigation
- Implemented custom light and dark themes
- Conducted functional testing and debugging

## Security and Privacy

- Database credentials are managed through local configuration files.
- Teacher passwords are hashed using bcrypt.
- Attendance records require teacher confirmation.
- Biometric verification includes identity consistency and liveness checks.

Biometric information is sensitive personal data.

Real-world implementation requires appropriate consent, secure storage, access controls, retention policies, and further security validation.

## Limitations

- Recognition performance depends on environmental conditions and input quality.
- Similar facial or vocal characteristics may result in incorrect predictions.
- Liveness verification is a prototype and is not production-grade anti-spoofing technology.
- Speaker recognition does not provide complete protection against recorded or synthetic audio.
- Formal recognition accuracy benchmarking has not yet been conducted.
- Cloud deployment requires additional testing.

## Future Enhancements

- Advanced presentation attack detection
- Voice replay and synthetic audio detection
- Improved biometric recognition accuracy
- Attendance analytics and visualization
- Automated attendance report generation
- CSV and PDF report export
- Mobile interface optimization
- Enhanced role-based access control
- Cloud deployment and scalability

## Project Status

- Core application development: Completed
- Biometric recognition integration: Completed
- Liveness verification prototype: Implemented
- Local functional testing: Conducted
- Cloud deployment: Pending
- Advanced security validation: Pending

---

AttendAI — Intelligent Biometric Attendance Management
