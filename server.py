from flask import Flask, render_template, request, jsonify, session
import socket
import os
from datetime import datetime
import uuid
import stripe

app = Flask(__name__, static_folder='templates', static_url_path='')
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')

# ============= НАСТРОЙКИ STRIPE (используйте .env файл для реальных ключей) =============
stripe.api_key = os.environ.get('STRIPE_SECRET_KEY')
PUBLISHABLE_KEY = os.environ.get('STRIPE_PUBLISHABLE_KEY')

PRINTER_IP = os.environ.get('PRINTER_IP', 'USE YOUR PRINTER'S IP ADDRESS')
PRINTER_PORT = 9100

def print_receipt(cart, total, order_id, customer_name, payment_method):
    try:
        receipt = []
        receipt.append("\x1B\x40")
        receipt.append("\n\n")
        receipt.append("=" * 32)
        receipt.append("      CHILLGRILL")
        receipt.append("=" * 32)
        receipt.append(f"Zakaz: #{order_id}")
        receipt.append(f"Klient: {customer_name}")
        receipt.append(f"Oplata: {payment_method}")
        receipt.append(f"Vremya: {datetime.now().strftime('%d.%m.%Y %H:%M')}")
        receipt.append("-" * 32)
        
        for item in cart:
            name = item.get('name', '')
            price = item.get('price', 0)
            details = item.get('details', '')
            receipt.append(f"{name} - {price} THB")
            if details:
                for line in details.split(' • '):
                    receipt.append(f"  {line}")
            receipt.append("")
        
        receipt.append("-" * 32)
        receipt.append(f"ITOGO: {total} THB")
        receipt.append("=" * 32)
        receipt.append("Spasibo za zakaz!")
        receipt.append("\n\n\n\n\n\n\n\n\n\n")
        receipt.append("\x1D\x56\x42\x00")
        
        receipt_text = "\n".join(receipt)
        
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect((PRINTER_IP, PRINTER_PORT))
        sock.send(receipt_text.encode('cp866', errors='replace'))
        sock.close()
        
        return True
    except Exception as e:
        print(f"Ошибка печати: {e}")
        return False

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/create-payment-intent', methods=['POST'])
def create_payment_intent():
    try:
        data = request.json
        total = data.get('total')
        customer_name = data.get('customer_name', 'Guest')
        cart = data.get('cart', [])
        order_id = str(uuid.uuid4())[:8]
        
        session['pending_order'] = {
            'cart': cart,
            'total': total,
            'customer_name': customer_name,
            'order_id': order_id
        }
        
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card', 'promptpay'],
            line_items=[{
                'price_data': {
                    'currency': 'thb',
                    'product_data': {
                        'name': f'Заказ #{order_id}',
                        'description': f'ChillGrill - {customer_name}'
                    },
                    'unit_amount': int(float(total) * 100),
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url='http://127.0.0.1:5000/payment-success?session_id={CHECKOUT_SESSION_ID}',
            cancel_url='http://127.0.0.1:5000/',
            metadata={
                'order_id': order_id,
                'customer_name': customer_name
            }
        )
        
        return jsonify({
            'success': True,
            'sessionId': checkout_session.id,
            'publishableKey': PUBLISHABLE_KEY
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/payment-success')
def payment_success():
    return """
    <!DOCTYPE html>
    <html>
    <head><title>Оплачено</title></head>
    <body style="text-align:center; padding:50px; font-family:Arial;">
        <h1 style="color:green;">✅ ОПЛАЧЕНО!</h1>
        <p>Ваш заказ успешно оплачен.</p>
        <a href="/">Вернуться в меню</a>
    </body>
    </html>
    """

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
