# 🧾 Personal Receipt Tracker

An end-to-end AI pipeline that turns messy photos of receipts into structured financial data. Built with FastAPI, Tesseract OCR, and a beautiful iOS-inspired dark UI.

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green?logo=fastapi&logoColor=white)
![Tesseract](https://img.shields.io/badge/Tesseract-OCR-orange)
![SQLite](https://img.shields.io/badge/SQLite-Database-blue?logo=sqlite&logoColor=white)

## ✨ Features

- **📸 OCR Receipt Scanning** - Upload receipt images and extract vendor, amount, and date automatically
- **✏️ Manual Editing** - Review and edit extracted data before saving (human-in-the-loop)
- **📊 Spending Dashboard** - Track daily, weekly, monthly, and yearly expenses
- **📆 Interactive Calendar** - iOS-style calendar view with expense indicators
- **📈 Financial Analytics** - Top vendors, daily averages, biggest expenses, and trends
- **🌙 Dark Mode UI** - Beautiful Notion-inspired dark theme

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Tesseract OCR installed on your system

```bash
# macOS
brew install tesseract

# Ubuntu/Debian
sudo apt-get install tesseract-ocr

# Windows
# Download from: https://github.com/UB-Mannheim/tesseract/wiki
```

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/personal-receipt-tracker.git
   cd personal-receipt-tracker
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   uvicorn app:app --reload
   ```

5. **Open in browser**
   ```
   http://127.0.0.1:8000
   ```

## 🐳 Docker

```bash
# Build
docker build -t receipt-tracker .

# Run
docker run -p 8000:8000 receipt-tracker
```

## 📁 Project Structure

```
Personal Receipt Tracker/
├── app.py              # FastAPI application & endpoints
├── engine.py           # OCR processing with Tesseract
├── processor.py        # Regex extraction (vendor, amount, date)
├── database.py         # SQLite persistence & analytics
├── requirements.txt    # Python dependencies
├── Dockerfile          # Container configuration
├── static/
│   ├── index.html      # Main UI
│   ├── style.css       # Dark theme styles
│   └── script.js       # Frontend logic
└── uploads/            # Temporary receipt storage
```

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Serve the web UI |
| `POST` | `/analyze` | OCR a receipt image (returns extracted data) |
| `POST` | `/save` | Save an expense to database |
| `GET` | `/stats` | Get spending stats (daily/weekly/monthly/yearly) |
| `GET` | `/history` | Get recent transactions |
| `GET` | `/analysis` | Get financial analytics |
| `GET` | `/calendar/{year}/{month}` | Get daily totals for a month |
| `GET` | `/expenses-by-date/{date}` | Get expenses for a specific date |
| `GET` | `/monthly-totals/{year}` | Get monthly totals for a year |
| `POST` | `/reset` | Clear all expense data |

## 🛠️ Tech Stack

- **Backend**: FastAPI, Uvicorn
- **OCR**: Tesseract, PyTesseract, OpenCV
- **Database**: SQLite
- **Frontend**: Vanilla HTML/CSS/JS
- **Styling**: iOS Calendar-inspired dark theme

## 📸 Screenshots

### Dashboard & Entry Form
Upload receipts and review extracted data before saving.

### Calendar View
Interactive iOS-style calendar showing expenses per day.

### Yearly Overview
12-month mini-calendar grid with today highlighted.

## 📝 License

MIT License - feel free to use for personal projects.

## 🤝 Contributing

Pull requests welcome! For major changes, please open an issue first.

---

Made with ❤️ and ☕
