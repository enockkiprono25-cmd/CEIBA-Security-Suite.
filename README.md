CEIBA Security Suite

An AI-Assisted Academic Support and Cybersecurity Platform

CEIBA Security Suite is a Python/Flask application combining an academic assistant with a rule-based cybersecurity event-processing component.

Features

Academic Support

- User registration and authentication.
- Course creation and academic document management.
- PDF, DOCX and PPTX text extraction.
- Contextual academic question answering.
- AI assistant conversations and conversation history.
- Lightweight conversation summaries.
- Configurable cloud AI integration.

CEIBA SENTINEL – Cybersecurity

- Structured security-event ingestion.
- Event validation and severity classification.
- Rule-based threat detection.
- Privilege-change event investigation.
- Critical security-event identification.
- Repeated login-failure analysis.
- Security incident creation and database persistence.

Current scope: The security engine processes submitted events. Live Windows Event Log collection, network scanning and packet capture are not yet implemented.

Technology Stack

- Python
- Flask
- Flask-SQLAlchemy
- SQLAlchemy
- Flask-Login
- Flask-WTF
- SQLite
- PostgreSQL support
- pypdf
- python-docx
- python-pptx

Project Structure

File or directory| Purpose
"app.py"| Main Flask application
"config.py"| Application configuration
"models.py"| Database models
"extensions.py"| Flask extensions
"event_processor.py"| Security-event processing
"threat_detector.py"| Rule-based detection engine
"academic/"| Academic document processing
"intelligence/"| AI assistant and intelligence services
"requirements.txt"| Dependencies

Installation

1. Create a virtual environment
   
py -m venv .venv

Windows PowerShell:

.\\.venv\\Scripts\\Activate.ps1

2. Install dependencies

   
pip install -r requirements.txt

4. Configure the application
   
$env:CEIBA_SECRET_KEY = "your-long-random-secret"


Set the required secret key:

Optional configuration:

- "DATABASE_URL" – Database connection.
- "CEIBA_UPLOAD_FOLDER" – Academic document storage location.
- "CEIBA_ENABLE_CLOUD" – Enables optional cloud AI.
- "OPENAI_API_KEY" – Cloud AI authentication.
- "CEIBA_SESSION_COOKIE_SECURE" – Secure session cookies when using HTTPS.

Never publish real API keys or application secrets.

4. Run CEIBA

python app.py

Security and Responsible AI

CEIBA is being developed around:

- Human-centred AI.
- Secure academic information management.
- Transparent security-event analysis.
- Human oversight.
- Accessible learning support.
- Offline-first development.
- Responsible AI integration.

Detection findings require human investigation and should not automatically be treated as proof of an attack.

Development Roadmap

- [x] User authentication.
- [x] Academic document processing.
- [x] Assistant conversation management.
- [x] Rule-based security-event analysis.
- [x] Security incident persistence.
- [ ] Local generative AI integration.
- [ ] Live Windows security-event collection.
- [ ] Role-based teacher and student permissions.
- [ ] Advanced security dashboard.
- [ ] Expanded offline AI capabilities.
- [ ] Automated testing and security auditing.

Project Vision

Our vision is to develop an integrated, human-centred platform where cybersecurity protection and intelligent academic assistance work together to create safer and more inclusive digital learning environments.

Author

Enock Kiprono

Kabarak University, Kenya

"GitHub Profile" (https://github.com/enockkiprono25-cmd)

Disclaimer

CEIBA Security Suite is under active development. It is not a replacement for professional enterprise cybersecurity solutions. Test all security capabilities independently before production deployment.
