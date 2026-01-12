document.addEventListener('DOMContentLoaded', () => {
    // State
    let calendarYear = new Date().getFullYear();
    let calendarMonth = new Date().getMonth() + 1; // 1-12
    let yearViewYear = new Date().getFullYear();
    let selectedDate = null;

    refreshAll();
    initCalendar();
    initYearView();

    const fileInput = document.getElementById('receiptInput');
    const loading = document.getElementById('loading');
    const uploadArea = document.getElementById('uploadArea');
    const rawTextDiv = document.getElementById('resRawText');

    const inputVendor = document.getElementById('inputVendor');
    const inputTotal = document.getElementById('inputTotal');
    const inputDate = document.getElementById('inputDate');

    const saveBtn = document.getElementById('saveBtn');
    const clearBtn = document.getElementById('clearFormBtn');
    const resetBtn = document.getElementById('resetBtn');

    let currentRawText = '';

    // Handle file upload -> Analyze only (no auto-save)
    fileInput.addEventListener('change', async (e) => {
        const file = e.target.files[0];
        if (!file) return;

        loading.classList.remove('hidden');
        uploadArea.style.opacity = '0.5';

        try {
            const formData = new FormData();
            formData.append('file', file);

            const res = await fetch('/analyze', { method: 'POST', body: formData });
            if (!res.ok) throw new Error('Analysis failed');

            const result = await res.json();

            if (result.status === 'success') {
                inputVendor.value = result.data.vendor || 'Unknown';
                inputTotal.value = result.data.total || '';
                inputDate.value = result.data.date || new Date().toISOString().split('T')[0];
                currentRawText = result.data.raw_text || '';
                rawTextDiv.textContent = currentRawText || 'No text extracted.';
            } else {
                alert('Error: ' + (result.error || 'Unknown error'));
            }
        } catch (err) {
            console.error(err);
            alert('Error analyzing receipt.');
        } finally {
            loading.classList.add('hidden');
            uploadArea.style.opacity = '1';
            fileInput.value = '';
        }
    });

    // Handle Save button
    saveBtn.addEventListener('click', async () => {
        const vendor = inputVendor.value.trim();
        const amount = parseFloat(inputTotal.value);
        const date = inputDate.value.trim();

        if (!vendor || isNaN(amount) || !date) {
            alert('Please fill in Vendor, Amount, and Date.');
            return;
        }

        const payload = { vendor, total: amount, date, raw_text: currentRawText };

        try {
            const res = await fetch('/save', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            if (res.ok) {
                clearForm();
                refreshAll();
                renderCalendar();
                renderYearView();
                const origText = saveBtn.innerText;
                saveBtn.innerText = '✓ Saved!';
                setTimeout(() => saveBtn.innerText = origText, 1500);
            } else {
                alert('Failed to save.');
            }
        } catch (err) {
            console.error(err);
            alert('Error saving data.');
        }
    });

    // Clear form
    clearBtn.addEventListener('click', clearForm);

    function clearForm() {
        inputVendor.value = '';
        inputTotal.value = '';
        inputDate.value = '';
        rawTextDiv.textContent = '';
        currentRawText = '';
    }

    // Reset database
    resetBtn.addEventListener('click', async () => {
        if (!confirm('Delete ALL spending history?')) return;
        await fetch('/reset', { method: 'POST' });
        refreshAll();
        renderCalendar();
        renderYearView();
    });

    // Refresh all data
    function refreshAll() {
        fetchStats();
        fetchAnalysis();
        fetchHistory();
    }

    // Fetch stats
    async function fetchStats() {
        try {
            const res = await fetch('/stats');
            const data = await res.json();
            const fmt = (n) => '$' + n.toFixed(2);
            document.getElementById('statDaily').innerText = fmt(data.daily);
            document.getElementById('statWeekly').innerText = fmt(data.weekly);
            document.getElementById('statMonthly').innerText = fmt(data.monthly);
            document.getElementById('statAnnual').innerText = fmt(data.annual);
        } catch (e) {
            console.error('Failed to load stats', e);
        }
    }

    // Fetch analysis
    async function fetchAnalysis() {
        try {
            const res = await fetch('/analysis');
            const data = await res.json();
            const fmt = (n) => '$' + n.toFixed(2);

            // Summary cards
            document.getElementById('dailyAvg').innerText = fmt(data.daily_average);
            document.getElementById('totalTx').innerText = data.total_transactions;
            
            if (data.highest_expense) {
                document.getElementById('highestExpense').innerText = fmt(data.highest_expense.total);
                document.getElementById('highestExpenseMeta').innerText = 
                    `${data.highest_expense.vendor} • ${data.highest_expense.date}`;
            } else {
                document.getElementById('highestExpense').innerText = '-';
                document.getElementById('highestExpenseMeta').innerText = '';
            }

            // Week grid
            const weekGrid = document.getElementById('weekGrid');
            const today = new Date().toISOString().split('T')[0];
            weekGrid.innerHTML = data.this_week_by_day.map(d => `
                <div class="day-card ${d.date === today ? 'today' : ''}">
                    <div class="day-name">${d.day}</div>
                    <div class="day-date">${d.date.slice(5)}</div>
                    <div class="day-amount ${d.total === 0 ? 'zero' : ''}">${fmt(d.total)}</div>
                </div>
            `).join('');

            // Top vendors
            const vendorList = document.getElementById('topVendors');
            if (data.top_vendors.length === 0) {
                vendorList.innerHTML = '<div class="history-empty">No data yet</div>';
            } else {
                vendorList.innerHTML = data.top_vendors.map((v, i) => `
                    <div class="vendor-row">
                        <span class="vendor-rank">#${i + 1}</span>
                        <span class="vendor-name">${v.vendor}</span>
                        <span class="vendor-count">${v.count}x</span>
                        <span class="vendor-total">${fmt(v.total)}</span>
                    </div>
                `).join('');
            }

        } catch (e) {
            console.error('Failed to load analysis', e);
        }
    }

    // Fetch history
    async function fetchHistory() {
        try {
            const res = await fetch('/history');
            const data = await res.json();
            const fmt = (n) => '$' + n.toFixed(2);

            const historyTable = document.getElementById('historyTable');
            if (data.length === 0) {
                historyTable.innerHTML = '<div class="history-empty">No transactions yet. Upload a receipt to get started!</div>';
            } else {
                historyTable.innerHTML = data.slice(0, 20).map(row => `
                    <div class="history-row">
                        <span class="history-date">${row.date}</span>
                        <span class="history-vendor">${row.vendor}</span>
                        <span class="history-amount">${fmt(row.total)}</span>
                    </div>
                `).join('');
            }
        } catch (e) {
            console.error('Failed to load history', e);
        }
    }

    // ============ CALENDAR ============
    function initCalendar() {
        document.getElementById('prevMonth').addEventListener('click', () => {
            calendarMonth--;
            if (calendarMonth < 1) { calendarMonth = 12; calendarYear--; }
            renderCalendar();
        });
        document.getElementById('nextMonth').addEventListener('click', () => {
            calendarMonth++;
            if (calendarMonth > 12) { calendarMonth = 1; calendarYear++; }
            renderCalendar();
        });
        renderCalendar();
    }

    async function renderCalendar() {
        const fmt = (n) => '$' + n.toFixed(2);
        const monthNames = ['January','February','March','April','May','June','July','August','September','October','November','December'];
        document.getElementById('calendarTitle').innerText = `${monthNames[calendarMonth-1]} ${calendarYear}`;

        // Fetch daily totals for this month
        let dailyTotals = {};
        try {
            const res = await fetch(`/calendar/${calendarYear}/${calendarMonth}`);
            dailyTotals = await res.json();
        } catch (e) { console.error(e); }

        const grid = document.getElementById('calendarGrid');
        const firstDay = new Date(calendarYear, calendarMonth - 1, 1);
        const lastDay = new Date(calendarYear, calendarMonth, 0);
        const daysInMonth = lastDay.getDate();
        let startDow = firstDay.getDay(); // 0=Sun (iOS style: Sunday first)

        const today = new Date().toISOString().split('T')[0];
        let html = '';

        // Day cell base style
        const dayStyle = 'display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 50px; border-radius: 8px; cursor: pointer; padding: 4px;';

        // Empty cells before first day
        for (let i = 0; i < startDow; i++) {
            html += `<div style="${dayStyle}"></div>`;
        }

        // Days
        for (let d = 1; d <= daysInMonth; d++) {
            const dateStr = `${calendarYear}-${String(calendarMonth).padStart(2,'0')}-${String(d).padStart(2,'0')}`;
            const total = dailyTotals[dateStr] || 0;
            const isToday = dateStr === today;
            const isSelected = dateStr === selectedDate;
            const hasExpense = total > 0;

            let bgColor = 'transparent';
            let border = 'none';
            let numColor = '#ddd';

            if (isToday) {
                bgColor = '#eb5757';
                numColor = '#fff';
            } else if (isSelected) {
                bgColor = '#2eaadc';
                numColor = '#fff';
            }

            html += `
                <div class="calendar-day${hasExpense ? ' has-expense' : ''}" data-date="${dateStr}" style="${dayStyle} background-color: ${bgColor};">
                    <span style="font-size: 16px; font-weight: 500; color: ${numColor}; ${isToday ? 'width: 28px; height: 28px; display: flex; align-items: center; justify-content: center; border-radius: 50%; background: #eb5757;' : ''}">${d}</span>
                    ${hasExpense ? `<span style="font-size: 9px; color: #888; margin-top: 2px;">${fmt(total)}</span>` : ''}
                </div>
            `;
        }

        grid.innerHTML = html;

        // Add click handlers
        grid.querySelectorAll('.calendar-day').forEach(el => {
            el.addEventListener('click', () => selectDate(el.dataset.date));
        });
    }

    async function selectDate(dateStr) {
        selectedDate = dateStr;
        renderCalendar(); // Re-render to show selection

        const fmt = (n) => '$' + n.toFixed(2);
        document.getElementById('selectedDateTitle').innerText = dateStr;

        try {
            const res = await fetch(`/expenses-by-date/${dateStr}`);
            const expenses = await res.json();

            const container = document.getElementById('dayExpenses');
            if (expenses.length === 0) {
                container.innerHTML = '<div class="history-empty">No expenses on this date</div>';
                document.getElementById('selectedDateTotal').innerText = '';
            } else {
                const total = expenses.reduce((sum, e) => sum + e.total, 0);
                document.getElementById('selectedDateTotal').innerText = fmt(total);
                container.innerHTML = expenses.map(e => `
                    <div class="history-row">
                        <span class="history-vendor">${e.vendor}</span>
                        <span class="history-amount">${fmt(e.total)}</span>
                    </div>
                `).join('');
            }
        } catch (e) {
            console.error(e);
        }
    }

    // ============ YEARLY VIEW ============
    function initYearView() {
        document.getElementById('prevYear').addEventListener('click', () => {
            yearViewYear--;
            renderYearView();
        });
        document.getElementById('nextYear').addEventListener('click', () => {
            yearViewYear++;
            renderYearView();
        });
        renderYearView();
    }

    async function renderYearView() {
        const fmt = (n) => '$' + n.toFixed(2);
        document.getElementById('yearTitle').innerText = yearViewYear;

        let monthlyData = [];
        try {
            const res = await fetch(`/monthly-totals/${yearViewYear}`);
            monthlyData = await res.json();
        } catch (e) { console.error(e); }

        const currentMonth = new Date().getMonth() + 1;
        const currentYear = new Date().getFullYear();
        const todayDate = new Date().getDate();

        const container = document.getElementById('monthsRow');
        container.innerHTML = monthlyData.map(m => {
            const isCurrent = (m.month === currentMonth && yearViewYear === currentYear);
            
            // Build mini calendar for this month
            const firstDay = new Date(yearViewYear, m.month - 1, 1);
            const lastDay = new Date(yearViewYear, m.month, 0);
            const daysInMonth = lastDay.getDate();
            const startDow = firstDay.getDay(); // 0=Sun
            
            let miniCalHtml = '';
            // Day names header
            miniCalHtml += `<div style="display: grid; grid-template-columns: repeat(7, 1fr); gap: 2px; margin-bottom: 4px;">`;
            ['S','M','T','W','T','F','S'].forEach(d => {
                miniCalHtml += `<span style="text-align: center; font-size: 9px; color: #666;">${d}</span>`;
            });
            miniCalHtml += `</div>`;
            
            // Days grid
            miniCalHtml += `<div style="display: grid; grid-template-columns: repeat(7, 1fr); gap: 2px;">`;
            for (let i = 0; i < startDow; i++) {
                miniCalHtml += `<span></span>`;
            }
            for (let d = 1; d <= daysInMonth; d++) {
                const isToday = isCurrent && d === todayDate;
                if (isToday) {
                    miniCalHtml += `<span style="text-align: center; font-size: 10px; color: #fff; background: #eb5757; border-radius: 50%; width: 18px; height: 18px; display: flex; align-items: center; justify-content: center; margin: auto;">${d}</span>`;
                } else {
                    miniCalHtml += `<span style="text-align: center; font-size: 10px; color: #999;">${d}</span>`;
                }
            }
            miniCalHtml += `</div>`;

            return `
                <div class="month-card" data-month="${m.month}" style="background: transparent; border: none; padding: 8px; cursor: pointer;">
                    <div style="font-size: 14px; color: ${isCurrent ? '#eb5757' : '#fff'}; font-weight: 600; margin-bottom: 8px;">${m.name}</div>
                    ${miniCalHtml}
                </div>
            `;
        }).join('');

        // Click to jump to that month in calendar
        container.querySelectorAll('.month-card').forEach(el => {
            el.addEventListener('click', () => {
                calendarYear = yearViewYear;
                calendarMonth = parseInt(el.dataset.month);
                renderCalendar();
                document.getElementById('calendarGrid').scrollIntoView({ behavior: 'smooth' });
            });
        });
    }
});
