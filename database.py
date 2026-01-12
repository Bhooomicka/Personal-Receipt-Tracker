import sqlite3
from datetime import datetime, timedelta

DB_NAME = "expenses.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vendor TEXT,
            total REAL,
            date TEXT,
            raw_text TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def add_expense(vendor, total, date, raw_text):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # Ensure date is stored consistently, default to today if missing
    if not date:
        date = datetime.now().strftime("%Y-%m-%d")
    
    c.execute('''
        INSERT INTO expenses (vendor, total, date, raw_text)
        VALUES (?, ?, ?, ?)
    ''', (vendor, total, date, raw_text))
    conn.commit()
    conn.close()

def get_stats():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Use the user-entered date field for calculations
    # This respects the actual receipt/expense date, not upload time
    
    now = datetime.now()
    today_str = now.strftime("%Y-%m-%d")
    
    # Calculate period boundaries
    # Weekly: Monday of current week
    days_since_monday = now.weekday()  # Monday=0, Sunday=6
    week_start = (now - timedelta(days=days_since_monday)).strftime("%Y-%m-%d")
    
    # Monthly: First day of current month
    month_start = now.strftime("%Y-%m-01")
    
    # Yearly: First day of current year
    year_start = now.strftime("%Y-01-01")

    stats = {
        "daily": 0.0,
        "weekly": 0.0,
        "monthly": 0.0,
        "annual": 0.0
    }

    # Daily: expenses where date = today
    c.execute("SELECT SUM(total) FROM expenses WHERE date = ?", (today_str,))
    stats["daily"] = c.fetchone()[0] or 0.0

    # Weekly: expenses from Monday of this week onwards
    c.execute("SELECT SUM(total) FROM expenses WHERE date >= ?", (week_start,))
    stats["weekly"] = c.fetchone()[0] or 0.0
    
    # Monthly: expenses from 1st of this month onwards
    c.execute("SELECT SUM(total) FROM expenses WHERE date >= ?", (month_start,))
    stats["monthly"] = c.fetchone()[0] or 0.0

    # Yearly: expenses from Jan 1st of this year onwards
    c.execute("SELECT SUM(total) FROM expenses WHERE date >= ?", (year_start,))
    stats["annual"] = c.fetchone()[0] or 0.0

    conn.close()
    return stats

def reset_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM expenses")
    conn.commit()
    conn.close()

def get_history(limit=50):
    """Get recent expenses sorted by date descending."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("""
        SELECT id, vendor, total, date, created_at 
        FROM expenses 
        ORDER BY date DESC, created_at DESC 
        LIMIT ?
    """, (limit,))
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_expenses_by_date(date_str):
    """Get all expenses for a specific date."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("""
        SELECT id, vendor, total, date, created_at 
        FROM expenses 
        WHERE date = ?
        ORDER BY created_at DESC
    """, (date_str,))
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_monthly_totals(year):
    """Get total spending for each month of a given year."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    monthly = []
    for month in range(1, 13):
        month_str = f"{year}-{month:02d}"
        c.execute("""
            SELECT SUM(total) FROM expenses 
            WHERE strftime('%Y-%m', date) = ?
        """, (month_str,))
        total = c.fetchone()[0] or 0.0
        monthly.append({
            "month": month,
            "name": datetime(year, month, 1).strftime("%b"),
            "total": round(total, 2)
        })
    
    conn.close()
    return monthly

def get_daily_totals_for_month(year, month):
    """Get daily totals for calendar view."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    month_str = f"{year}-{month:02d}"
    c.execute("""
        SELECT date, SUM(total) as total
        FROM expenses 
        WHERE strftime('%Y-%m', date) = ?
        GROUP BY date
    """, (month_str,))
    
    rows = c.fetchall()
    conn.close()
    return {row[0]: row[1] for row in rows}

def get_analysis():
    """Get financial analysis with breakdowns."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    now = datetime.now()
    
    # Period calculations
    days_since_monday = now.weekday()
    week_start = (now - timedelta(days=days_since_monday)).strftime("%Y-%m-%d")
    month_start = now.strftime("%Y-%m-01")
    year_start = now.strftime("%Y-01-01")
    
    analysis = {
        "weekly_breakdown": [],
        "monthly_breakdown": [],
        "top_vendors": [],
        "daily_average": 0.0,
        "total_transactions": 0,
        "highest_expense": None,
        "this_week_by_day": []
    }
    
    # Total transaction count
    c.execute("SELECT COUNT(*) FROM expenses")
    analysis["total_transactions"] = c.fetchone()[0] or 0
    
    # Daily average (this month)
    c.execute("""
        SELECT AVG(daily_total) FROM (
            SELECT SUM(total) as daily_total FROM expenses 
            WHERE date >= ? GROUP BY date
        )
    """, (month_start,))
    analysis["daily_average"] = round(c.fetchone()[0] or 0.0, 2)
    
    # Highest single expense
    c.execute("""
        SELECT vendor, total, date FROM expenses 
        ORDER BY total DESC LIMIT 1
    """)
    row = c.fetchone()
    if row:
        analysis["highest_expense"] = {"vendor": row[0], "total": row[1], "date": row[2]}
    
    # Top vendors by total spend
    c.execute("""
        SELECT vendor, SUM(total) as total_spent, COUNT(*) as count
        FROM expenses 
        GROUP BY vendor 
        ORDER BY total_spent DESC 
        LIMIT 5
    """)
    for row in c.fetchall():
        analysis["top_vendors"].append({
            "vendor": row[0],
            "total": round(row[1], 2),
            "count": row[2]
        })
    
    # This week breakdown by day
    for i in range(7):
        day_date = (now - timedelta(days=days_since_monday - i))
        day_str = day_date.strftime("%Y-%m-%d")
        day_name = day_date.strftime("%a")  # Mon, Tue, etc.
        
        c.execute("SELECT SUM(total) FROM expenses WHERE date = ?", (day_str,))
        day_total = c.fetchone()[0] or 0.0
        
        analysis["this_week_by_day"].append({
            "day": day_name,
            "date": day_str,
            "total": round(day_total, 2)
        })
    
    # Monthly breakdown (last 6 months)
    for i in range(6):
        month_offset = now.month - i
        year_offset = now.year
        while month_offset <= 0:
            month_offset += 12
            year_offset -= 1
        
        month_str = f"{year_offset}-{month_offset:02d}"
        month_name = datetime(year_offset, month_offset, 1).strftime("%b %Y")
        
        c.execute("""
            SELECT SUM(total) FROM expenses 
            WHERE strftime('%Y-%m', date) = ?
        """, (month_str,))
        month_total = c.fetchone()[0] or 0.0
        
        analysis["monthly_breakdown"].append({
            "month": month_name,
            "total": round(month_total, 2)
        })
    
    conn.close()
    return analysis

# Initialize on import
init_db()
