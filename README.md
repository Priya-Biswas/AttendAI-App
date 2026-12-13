# AttendAI — AI-Powered Attendance Management System

AttendAI is an AI-powered attendance management application
that simplifies classroom attendance using facial recognition
and voice recognition.

The application provides separate teacher and student portals,
automated attendance recording, subject management, and
database-backed attendance tracking.

## Live Demo

https://attendai-system.streamlit.app/

## Key Features

### Teacher Portal

- Teacher login and registration
- Create and manage subjects
- Share class invitation links and QR codes
- Group photo-based attendance
- Multiple-photo face analysis
- Voice-based attendance
- Unmatched face detection
- Review and confirm attendance
- View attendance history in Indian Standard Time (IST)

### Student Portal

- Face-based login and registration
- Voice profile registration
- Subject enrollment using class codes and invitation links
- View total and attended classes
- Unenroll from subjects

### User Interface

- Light and dark themes
- Custom AttendAI branding
- Interactive attendance dashboards
- Attendance confirmation dialogs

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | User interface |
| Supabase | Backend and database |
| PostgreSQL | Data storage |
| dlib | Facial recognition |
| PyTorch | Deep learning |
| NumPy | Numerical processing |
| Pandas | Attendance data processing |
| Git and GitHub | Version control |
| Streamlit Community Cloud | Deployment |

## System Architecture

```text
Teacher / Student
        |
   Streamlit UI
        |
 Python Application
        |
 Face and Voice Recognition
        |
 Supabase / PostgreSQL
        |
 Attendance Records
```

## Project Structure

```text
AttendAI-App/
├── assets/
├── src/
│   ├── components/
│   ├── database/
│   ├── pipelines/
│   ├── screens/
│   └── ui/
├── .streamlit/
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/Priya-Biswas/AttendAI-App.git
cd AttendAI-App
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment on Windows

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Supabase

Create a `.streamlit/secrets.toml` file.

```toml
SUPABASE_URL = "your_supabase_url"
SUPABASE_KEY = "your_supabase_key"
```

Configure the required database tables and relationships.

Never commit actual credentials to GitHub.

### 6. Run the application

```bash
streamlit run app.py
```

## Testing and Validation

- Local and cloud application testing
- Teacher and student dashboard testing
- Attendance storage and retrieval
- Student attendance count updates
- UTC timestamp storage and IST display
- Light and dark theme testing

## Limitations

- Photo verification does not include liveness detection.
- Recognition accuracy depends on image and audio quality.
- Unmatched faces may require manual review.
- Historical timestamps may require correction.
- The application is an educational prototype, not a
  production-ready biometric authentication system.
- Biometric data must be collected with informed consent.

## Future Improvements

- Facial liveness and anti-spoofing detection
- Attendance analytics and visualization
- CSV and PDF attendance reports
- Improved recognition accuracy
- Enhanced authentication and access controls

## Developer

**Priya Biswas**

B.Tech in Computer Science and Engineering

GitHub: https://github.com/Priya-Biswas

## Project Contributions

- Customized application branding and user interface
- Improved facial and voice attendance workflows
- Implemented light and dark themes
- Improved attendance reporting and timezone handling
- Configured database connectivity and cloud deployment
- Performed functional testing and debugging

## Project Screenshots

### Homepage — Light Mode
![Light Mode](screenshots/home-light.png)

### Homepage — Dark Mode
![Dark Mode](screenshots/home-dark.png)

### Teacher Login
![Teacher Login](screenshots/teacher-login.png)

### Teacher Dashboard
![Teacher Dashboard](screenshots/teacher-dashboard.png)

### Attendance Records
![Attendance Records](screenshots/attendance-records.png)

### Subject Management
![Manage Subjects](screenshots/manage-subjects.png)

### Student Dashboard
![Student Dashboard](screenshots/student-dashboard.png)

### Student Login
![Student Login](screenshots/student-login.png)
