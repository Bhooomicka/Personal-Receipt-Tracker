from fastapi import FastAPI, File, UploadFile
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import shutil
import os
import engine
from processor import ReceiptProcessor
import database
from pydantic import BaseModel

app = FastAPI(title="Personal Receipt Intelligence")

# Mount the static directory
app.mount("/static", StaticFiles(directory="static"), name="static")

processor = ReceiptProcessor()

class ExpenseItem(BaseModel):
    vendor: str
    total: float
    date: str
    raw_text: str = ""

@app.post("/analyze")
async def analyze_receipt(file: UploadFile = File(...)):
    # Security Layer: Validate File Type
    if file.content_type not in ["image/jpeg", "image/png", "image/jpg"]:
        return {"status": "error", "error": f"Invalid file type: {file.content_type}. Only JPG/PNG allowed."}
    
    # 1. Save uploaded file temporarily
    temp_filename = f"temp_{file.filename}"
    with open(temp_filename, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        # 2. Run OCR (The Detection Win)
        valid, msg = engine.validate_image(temp_filename)
        if not valid:
            return {"status": "error", "error": msg}
            
        raw_text = engine.extract_text(temp_filename)
        
        # 3. Run Intelligence (The DS Win)
        structured_data = processor.process_receipt(raw_text)
        
        # NOTE: We do NOT save to DB here anymore. We wait for user confirmation.
        
        return {
            "status": "success",
            "filename": file.filename,
            "data": structured_data
        }
        
    finally:
        # Cleanup
        if os.path.exists(temp_filename):
            os.remove(temp_filename)

@app.post("/save")
def save_expense(expense: ExpenseItem):
    database.add_expense(
        vendor=expense.vendor,
        total=expense.total,
        date=expense.date,
        raw_text=expense.raw_text
    )
    return {"status": "success", "message": "Expense saved to database."}

@app.get("/stats")
def get_dashboard_stats():
    return database.get_stats()

@app.get("/history")
def get_expense_history():
    return database.get_history()

@app.get("/expenses-by-date/{date}")
def get_expenses_by_date(date: str):
    return database.get_expenses_by_date(date)

@app.get("/monthly-totals/{year}")
def get_monthly_totals(year: int):
    return database.get_monthly_totals(year)

@app.get("/calendar/{year}/{month}")
def get_calendar_data(year: int, month: int):
    return database.get_daily_totals_for_month(year, month)

@app.get("/analysis")
def get_financial_analysis():
    return database.get_analysis()

@app.post("/reset")
def reset_data():
    database.reset_db()
    return {"status": "success", "message": "All data wiped."}

@app.get("/")
def home():
    return FileResponse('static/index.html')
