import io
import os
from flask import Flask, render_template, request, send_file
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from datetime import datetime

app = Flask(__name__)

# --- SERIAL NUMBER LOGIC ---
def get_next_serial():
    serial_file = "serial.txt"
    if not os.path.exists(serial_file):
        with open(serial_file, "w") as f:
            f.write("1001") # Start at 1001
    
    with open(serial_file, "r") as f:
        current_serial = int(f.read())
    
    # Save the next one for later
    with open(serial_file, "w") as f:
        f.write(str(current_serial + 1))
    
    return f"{current_serial:04d}"

# --- ROUTES ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    # 1. Capture Form Data
    company = request.form.get('company', 'My Company')
    address = request.form.get('address', '')
    phone = request.form.get('phone', '')
    customer = request.form.get('customer', 'Valued Customer')
    date_input = request.form.get('date')
    payment = request.form.get('payment', 'Cash')
    tax_rate = float(request.form.get('tax_rate', 0)) / 100
    discount = float(request.form.get('discount', 0))

    # 2. Process Date & Day
    try:
        date_obj = datetime.strptime(date_input, "%Y-%m-%d")
        full_date = date_obj.strftime("%A, %d %B %Y")
    except:
        full_date = datetime.now().strftime("%A, %d %B %Y")

    # 3. Capture Multiple Items
    names = request.form.getlist('item_name[]')
    qtys = request.form.getlist('item_qty[]')
    prices = request.form.getlist('item_price[]')

    # 4. Generate PDF in Memory
    serial_no = get_next_serial()
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Center-alignment setup
    r_width = 350
    m_left = (width - r_width) / 2
    m_right = m_left + r_width

    # Start Drawing
    y = height - 50
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(width/2, y, company.upper())
    
    c.setFont("Helvetica", 9)
    y -= 15
    c.drawCentredString(width/2, y, address)
    y -= 12
    c.drawCentredString(width/2, y, f"Tel: {phone}")
    
    y -= 20
    c.line(m_left, y, m_right, y)
    
    y -= 15
    c.setFont("Helvetica-Bold", 10)
    c.drawString(m_left, y, f"RECEIPT NO: #{serial_no}")
    c.drawRightString(m_right, y, f"DATE: {full_date}")
    
    y -= 15
    c.drawString(m_left, y, f"CUSTOMER: {customer}")
    c.drawRightString(m_right, y, f"PAYMENT: {payment}")
    
    y -= 10
    c.line(m_left, y, m_right, y)

    # Table Header
    y -= 20
    c.setFont("Helvetica-Bold", 10)
    c.drawString(m_left, y, "Item Description")
    c.drawCentredString(m_left + 220, y, "Qty")
    c.drawRightString(m_right, y, "Total")

    # Item List Logic
    y -= 10
    c.setFont("Helvetica", 10)
    subtotal = 0
    for n, q, p in zip(names, qtys, prices):
        if not n: continue
        q_val = int(q)
        p_val = float(p)
        line_total = q_val * p_val
        subtotal += line_total
        
        y -= 15
        c.drawString(m_left, y, n)
        c.drawCentredString(m_left + 220, y, str(q_val))
        c.drawRightString(m_right, y, f"₦{line_total:,.2f}")

    # Calculations Section
    y -= 30
    c.line(m_left + 180, y + 15, m_right, y + 15)
    
    tax_val = subtotal * tax_rate
    grand_total = (subtotal + tax_val) - discount

    # Summary Text
    c.drawString(m_left + 180, y, "Subtotal:")
    c.drawRightString(m_right, y, f"₦{subtotal:,.2f}")
    
    y -= 15
    c.drawString(m_left + 180, y, f"Tax ({tax_rate*100}%):")
    c.drawRightString(m_right, y, f"₦{tax_val:,.2f}")
    
    y -= 15
    c.drawString(m_left + 180, y, "Discount:")
    c.drawRightString(m_right, y, f"-₦{discount:,.2f}")

    y -= 25
    c.setFont("Helvetica-Bold", 12)
    c.drawString(m_left + 180, y, "GRAND TOTAL:")
    c.drawRightString(m_right, y, f"₦{max(0, grand_total):,.2f}")

    y -= 50
    c.setFont("Helvetica-Oblique", 9)
    c.drawCentredString(width/2, y, "Thank you for your business!")

    c.showPage()
    c.save()
    
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name=f"Receipt_{serial_no}.pdf", mimetype='application/pdf')

if __name__ == '__main__':
    app.run(debug=True)