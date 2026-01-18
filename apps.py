import io
import os
from flask import Flask, render_template, request, send_file
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.graphics.barcode import code128
from reportlab.lib.units import mm
from datetime import datetime
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('DejaVuSans', 'DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DejaVuSans-Bold', 'DejaVuSans-Bold.ttf'))

app = Flask(__name__)

def get_next_serial():
    serial_file = "serial.txt"
    if not os.path.exists(serial_file):
        with open(serial_file, "w") as f: f.write("1000")
    with open(serial_file, "r") as f:
        try:
            val = int(f.read().strip())
        except:
            val = 1000
    with open(serial_file, "w") as f:
        f.write(str(val + 1))
    return f"{val:05d}"

@app.route('/')
def index():
    return render_template('app.html')

@app.route('/generate', methods=['POST'])
def generate():
    # 1. Collect Form Data
    company = request.form.get('company', 'SUPERMARKET').upper()
    address = request.form.get('address', '')
    phone = request.form.get('phone', '')
    cashier = request.form.get('cashier', 'Staff')
    date_input = request.form.get('date')
    payment_method = request.form.get('payment_method', 'CASH') # New field
    amt_paid = float(request.form.get('amt_paid', 0) or 0)

    # 2. Date Formatting Logic
    try:
        date_obj = datetime.strptime(date_input, "%Y-%m-%d")
        # Format: Day Name, Day Month Year (e.g., Sunday, 04 Jan 2026)
        formatted_date = date_obj.strftime("%A, %d %b %Y")
    except:
        formatted_date = datetime.now().strftime("%A, %d %b %Y")

    names = request.form.getlist('item_name[]')
    qtys = request.form.getlist('item_qty[]')
    prices = request.form.getlist('item_price[]')

    # 3. PDF Setup
    serial_no = get_next_serial()
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    r_width = 200 
    m_left = (width - r_width) / 2
    m_right = m_left + r_width
    y = height - 80

    # Header
    c.setFont("DejaVuSans-Bold", 8)
    c.drawCentredString(width/2, y, company)
    c.setFont("DejaVuSans", 7)
    y -= 15
    c.drawCentredString(width/2, y, address)
    y -= 12
    c.drawCentredString(width/2, y, f"Tel: {phone}")
    
    y -= 15
    c.setDash(1, 2)
    c.line(m_left, y, m_right, y)
    
    y -= 15
    c.setFont("DejaVuSans", 7)
    c.drawString(m_left, y, f"Cashier: {cashier}")
    c.drawRightString(m_right, y, f"Receipt: #{serial_no}")
    
    y -= 15
    c.drawString(m_left, y, f"Date: {formatted_date}") # Showing the custom date
    
    y -= 10
    c.line(m_left, y, m_right, y)

    # Table
    y -= 20
    c.setFont("DejaVuSans-Bold", 8)
    c.drawString(m_left, y, "Item")
    c.drawCentredString(m_left + 130, y, "Qty")
    c.drawRightString(m_right, y, "Price")

    y -= 10
    c.setFont("DejaVuSans", 8)
    subtotal = 0
    for n, q, p in zip(names, qtys, prices):
        if not n: continue
        line_total = int(q) * float(p)
        subtotal += line_total
        y -= 12
        c.drawString(m_left, y, n[:18])
        c.drawCentredString(m_left + 130, y, str(q))
        c.drawRightString(m_right, y, f"₦{line_total:,.2f}")

    # Totals & Payment Method
    y -= 25
    c.line(m_left, y+15, m_right, y+15)
    c.setFont("DejaVuSans-Bold", 10)
    c.drawString(m_left, y, "TOTAL")
    c.drawRightString(m_right, y, f"₦{subtotal:,.2f}")
    
    y -= 18
    c.setFont("DejaVuSans", 8)
    c.drawString(m_left, y, f"METHOD: {payment_method.upper()}") # Payment Method Displayed
    c.drawRightString(m_right, y, f"PAID: ₦{amt_paid:,.2f}")
    
    y -= 15
    change = amt_paid - subtotal
    c.drawString(m_left, y, "CHANGE")
    c.drawRightString(m_right, y, f"₦{max(0, change):,.2f}")

    # Barcode
    y -= 50
    barcode = code128.Code128(serial_no, barHeight=8*mm, barWidth=0.3*mm)
    barcode.drawOn(c, width/2 - 30*mm, y)
    
    y -= 20
    c.drawCentredString(width/2, y, "THANK YOU FOR YOUR PATRONAGE")

    c.showPage()
    c.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name=f"Receipt_{serial_no}.pdf", mimetype='application/pdf')

if __name__ == '__main__':
    app.run(debug=True)