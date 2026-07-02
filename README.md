# Government-Issued PII Detection & Redaction Suite

This application was developed as a production-grade prototype for the Smart India Hackathon (SIH). It scans uploaded documents (PDF, DOCX, XLSX, CSV, TXT) and images (PNG, JPG, etc.) for sensitive Indian government-issued Personally Identifiable Information (PII) such as Aadhaar, PAN, Passport, Driving License, Voter ID, GSTIN, bank accounts, IFSC codes, and UPI IDs. It enables full or partial redaction and generates compliance summary reports.

---

## 🛠️ Technology Stack

* **Frontend**: React (v18), Vite, Tailwind CSS (v3), Axios, Lucide Icons, React Router.
* **Backend**: Python (v3.10+), FastAPI, SQLAlchemy ORM.
* **Database**: PostgreSQL (with automated SQLite fallback for local developer setups).
* **AI & Parsing NLP Engine**: Microsoft Presidio, spaCy (`en_core_web_sm`), Custom Regular Expressions, Checksum Validators (Verhoeff & Luhn).
* **OCR & Document Reading**: Tesseract OCR, pdf2image (Poppler-based scanned page parsing), pdfplumber, python-docx, openpyxl, pandas.
* **Reporting & Exports**: ReportLab (PDF layout engine).

---

## 📂 Project Directory Layout

```
government-pii-detector/
├── backend/
│   ├── app/
│   │   ├── core/            # Text extraction, PII scanning, Redactors, PDF reports
│   │   ├── routers/         # Authentication, Scanning, Log retrieval endpoints
│   │   ├── config.py        # Environment variables & system paths configuration
│   │   ├── database.py      # SQLAlchemy connection & fallback configurations
│   │   ├── models.py        # User, ScanLog, and PiiEntity ORM classes
│   │   ├── schemas.py       # Pydantic schema validation layers
│   │   ├── crud.py          # Database operations helper functions
│   │   └── main.py          # FastAPI application configuration
│   ├── tests/               # Pytest unit testing suites
│   ├── requirements.txt     # Python backend dependencies
│   └── run.py               # Hot-reloading FastAPI local server bootloader
├── frontend/
│   ├── src/
│   │   ├── components/      # UI panels: Dashboard, Results, Upload, Logs, Auth
│   │   ├── context/         # AuthContext JWT state managers
│   │   ├── utils/           # Axios networking client helper configs
│   │   └── App.jsx          # Client pages router binds
│   ├── tailwind.config.js   # Tailwind style directives
│   ├── vite.config.js       # Vite bundler, ports & API proxy setup
│   └── package.json         # Node packages & build scripts
├── docker-compose.yml       # Production-ready compose orchestrator
└── README.md                # System documentation
```

---

## 🚀 Running the Application Locally

### 1. Prerequisites (Windows System Binaries)

For scanned PDF and Image OCR support, you must install the following binaries on your host system:

* **Tesseract OCR**:
  1. Download the Windows installer from [UB Mannheim Tesseract GitHub](https://github.com/UB-Mannheim/tesseract/wiki).
  2. Run the installer. By default, it installs to `C:\Program Files\Tesseract-OCR\tesseract.exe`.
  3. Ensure it is added to your System Environment variables PATH.
* **Poppler** (Required for PDF-to-image extraction):
  1. Download the Windows binary (e.g. from [poppler-windows-binaries](https://github.com/oschwartz10612/poppler-windows)).
  2. Extract the folder and add its `bin/` directory to your System PATH variables.

### 2. Booting the FastAPI Backend

1. Navigate to the `backend` folder.
2. Create and activate a python virtual environment:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Start the backend:
   ```bash
   python run.py
   ```
   *Note: The backend automatically tests PostgreSQL connection on `localhost:5432`. If not running, it gracefully falls back to creating `pii_detector.db` locally (SQLite) so you can test right away.*

### 3. Booting the React Client

1. Navigate to the `frontend` folder.
2. Install npm packages:
   ```bash
   npm install
   ```
3. Start the Vite dev server:
   ```bash
   npm run dev
   ```
4. Open your browser and navigate to `http://localhost:5173`.

---

## 🧪 Running Unit Tests

To run the Pytest verification checks on Verhoeff check sums, Luhn card digits, and custom regex pattern matches:

1. Navigate to the `backend` folder.
2. Execute pytest:
   ```bash
   pytest -v
   ```

---

## 🐳 Docker Deployment (Full Stack)

To deploy the entire production stack (Nginx Front, FastAPI Back, PostgreSQL DB) in containerized isolation:

1. Ensure Docker Desktop is active on your machine.
2. Open terminal at the root project directory containing `docker-compose.yml`.
3. Run the compose build command:
   ```bash
   docker-compose up --build
   ```
4. The React application will be active and listening at `http://localhost`. The backend api handles queries at `http://localhost:8000`.
