from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from datetime import datetime

def create_professional_receipt():
    # 1. Inputs
    company_name = input("Company Name: ")
    company_address = input("Company Address: ")
    company_phone = input("Company Phone: ")
    customer_name = input("Customer Name: ")
    
    # Manual Date Input
    date_str = input("Enter Date (YYYY-MM-DD): ") # Example: 2026-01-04
    try:
        # Convert string to date object to find the Day of the week
        date_obj = datetime.strptime(date_str, "%Y-%m-%d")
        full_date = date_obj.strftime("%A, %d %B %Y") # Sunday, 04 January 2026
    except ValueError:
        print("Invalid date format! Using current date instead.")
        date_obj = datetime.now()
        full_date = date_obj.strftime("%A, %d %B %Y")

    payment_method = input("Payment Method (Cash/Card/Transfer): ")

    items = []
    while True:
        name = input("\nItem (or 'done'): ")
        if name.lower() == 'done': break
        qty = int(input("Qty: "))
        price = float(input("Price: "))
        items.append((name, qty, price))

    # 2. PDF Setup - Centering Logic
    filename = f"Receipt_{date_str}.pdf"
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    # Define receipt dimensions (narrower for professional look)
    receipt_width = 300
    margin_left = (width - receipt_width) / 2  # This centers the receipt
    margin_right = margin_left + receipt_width

    # 3. Start Drawing
    y = height - 50

    # Header
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(width/2, y, company_name.upper())
    
    c.setFont("Helvetica", 9)
    y -= 15
    c.drawCentredString(width/2, y, company_address)
    y -= 12
    c.drawCentredString(width/2, y, f"Tel: {company_phone}")
    
    # Divider
    y -= 15
    c.line(margin_left, y, margin_right, y)
    
    # Info Section
    y -= 20
    c.setFont("Helvetica-Bold", 10)
    c.drawString(margin_left, y, f"DATE:")
    c.setFont("Helvetica", 10)
    c.drawRightString(margin_right, y, full_date)
    
    y -= 15
    c.setFont("Helvetica-Bold", 10)
    c.drawString(margin_left, y, f"CUSTOMER:")
    c.setFont("Helvetica", 10)
    c.drawRightString(margin_right, y, customer_name)

    y -= 10
    c.line(margin_left, y, margin_right, y)

    # Table Headers
    y -= 20
    c.setFont("Helvetica-Bold", 10)
    c.drawString(margin_left, y, "Item")
    c.drawCentredString(margin_left + 180, y, "Qty")
    c.drawRightString(margin_right, y, "Total")

    # Items
    y -= 5
    c.setFont("Helvetica", 10)
    subtotal = 0
    for name, qty, price in items:
        y -= 15
        line_total = qty * price
        subtotal += line_total
        c.drawString(margin_left, y, name)
        c.drawCentredString(margin_left + 180, y, str(qty))
        c.drawRightString(margin_right, y, f"${line_total:,.2f}")

    # Calculations
    y -= 25
    c.line(margin_left + 150, y+15, margin_right, y+15)
    c.drawString(margin_left + 150, y, "Subtotal:")
    c.drawRightString(margin_right, y, f"${subtotal:,.2f}")
    
    y -= 15
    c.setFont("Helvetica-Bold", 11)
    c.drawString(margin_left + 150, y, "TOTAL:")
    c.drawRightString(margin_right, y, f"${subtotal:,.2f}")

    y -= 30
    c.setFont("Helvetica-Oblique", 9)
    c.drawCentredString(width/2, y, f"Paid via {payment_method}")
    y -= 12
    c.drawCentredString(width/2, y, "Thank you for your patronage!")

    c.save()
    print(f"\nCreated: {filename}")

if __name__ == "__main__":
    create_professional_receipt()