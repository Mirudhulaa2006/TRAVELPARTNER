# WanderMate — Full-Stack Virtual Travel Partner

A beginner-friendly full-stack project using **HTML, CSS, JavaScript, Python Flask and SQLite**.

## Features
- Destination cards and category filters
- Trip details form (destination, dates, travellers, travel style and budget)
- Editable day-by-day itinerary
- Expense tracker and budget progress bar
- Packing checklist with custom items
- Flask REST API backend
- SQLite database for persistent storage
- Server-side validation and clear API error responses

## Requirements
- Python 3.9 or newer
- VS Code
- Internet connection for Google Fonts (optional; the app still works without it)

## Run in VS Code (Windows)
1. Extract the ZIP and open the `virtual-travel-partner-fullstack` folder in VS Code.
2. Open **Terminal → New Terminal**.
3. Create a virtual environment:

```bash
py -m venv .venv
.venv\Scripts\activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Start the backend:

```bash
python app.py
```

6. Open this address in your browser: **http://127.0.0.1:5000**

## Run in VS Code (macOS / Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then visit **http://127.0.0.1:5000**.

**Important:** Do not open `index.html` directly or use Live Server for this full-stack version. The Flask server serves the frontend and API together. Keep the terminal running while using the website.

## Backend API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Check backend status |
| GET | `/api/state` | Get trip, itinerary, expenses and packing list |
| PUT | `/api/trip` | Save trip details |
| POST | `/api/itinerary` | Add an itinerary day |
| PATCH | `/api/itinerary/<id>` | Edit a day |
| DELETE | `/api/itinerary/<id>` | Delete a day |
| POST | `/api/expenses` | Add an expense |
| DELETE | `/api/expenses/<id>` | Delete an expense |
| POST | `/api/packing` | Add a packing item |
| PATCH | `/api/packing/<id>` | Mark a packing item done/undone |
| POST | `/api/packing/reset` | Restore default packing items |
| POST | `/api/reset` | Reset trip, itinerary and expenses |

## Database
SQLite creates `wandermate.db` automatically in the project folder when you first run `app.py`. It stores the trip, itinerary, expenses and packing list. Keep this file if you want to keep your local data. Do not commit personal travel data to a public GitHub repository.

## Upload to GitHub

Create a new repository on GitHub, then run these commands from the project folder:

```bash
git init
git add .
git commit -m "Build full-stack Virtual Travel Partner"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/virtual-travel-partner.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. Add a `.gitignore` before pushing so your local database and virtual environment are not uploaded.

## Project structure

```text
virtual-travel-partner-fullstack/
├── app.py             # Flask backend and REST API
├── index.html         # Frontend structure
├── style.css          # Responsive styling
├── script.js          # Frontend logic and API calls
├── requirements.txt   # Python dependencies
├── .gitignore         # Files excluded from Git
└── README.md          # Setup and API documentation
```

## Current limitations
This is a local full-stack learning project. It does not yet include user login, cloud hosting, live maps, flight/hotel booking APIs or multi-user accounts. The Flask development server is for learning and local testing, not production deployment.
