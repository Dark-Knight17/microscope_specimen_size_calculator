# Microscope Specimen Size Calculator

A full-stack scientific software application developed for CSC 442 (Computational Biology & Interdisciplinary Studies). This application calculates the real-world size of a microscope specimen based on measured size and magnification factor.

## Formula
`Real Size = Measured Size (mm) / Magnification Factor`

## Project Phases
This repository contains all 5 phases of development:
1. **Core CLI:** A command-line interface for quick calculations.
2. **Database:** SQLite integration for persistent history storage.
3. **Desktop GUI:** A Python Tkinter application with image upload support.
4. **Web Application:** A responsive Flask web app with full CRUD operations.
5. **Deployment:** Configuration for hosting on platforms like Render.

## Project Structure
```
project-root/
│
├── cli/                 # Phase 1: CLI Version
│   └── calculator.py
│
├── core/                # Shared Business Logic & DB
│   ├── calculator.py
│   ├── units.py
│   ├── microscopes.py
│   ├── validators.py
│   └── database.py
│
├── desktop_gui/         # Phase 3: Tkinter GUI
│   └── app.py
│
├── web_app/             # Phase 4: Flask Web App
│   ├── app.py
│   ├── templates/
│   ├── static/
│   └── uploads/
│
├── database/            # SQLite Database Folder
│   └── microscope.db
│
├── requirements.txt     # Dependencies
└── README.md            # Documentation
```

## Setup Instructions

### Prerequisites
- Python 3.12 or higher

### Installation
1. Clone the repository.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Applications

### 1. CLI Version
```bash
python cli/calculator.py
```

### 2. Desktop GUI
```bash
python desktop_gui/app.py
```

### 3. Web Application
```bash
python web_app/app.py
```
Then visit `http://127.0.0.1:5000` in your browser.

## Deployment to Render

This application is ready for deployment on [Render](https://render.com).

### Steps:
1. Create a new **Web Service** on Render.
2. Connect this GitHub repository.
3. Select **Python** as the environment.
4. Set the **Build Command**:
   ```bash
   pip install -r requirements.txt
   ```
5. Set the **Start Command**:
   ```bash
   gunicorn --bind 0.0.0.0:$PORT web_app.app:app
   ```
6. (Recommended) Add a **Persistent Disk** and mount it to `/database` to ensure your SQLite data persists across deployments.

## Authors
- **Israel** - Student, CSC 442

## License
University Project - CSC 442
