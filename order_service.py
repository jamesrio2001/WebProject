from flask import Flask, request, Response, render_template
import xml.etree.ElementTree as ET
import requests
import os

app = Flask(__name__)

INVENTORY_URL = 'http://127.0.0.1:5001/update_inventory'
PAYMENT_URL = 'http://127.0.0.1:5002/process_payment'

# ✨ Format XML (pretty print)
def indent(elem, level=0):
    i = "\n" + level * "  "
    if len(elem):
        if not elem.text or not elem.text.strip():
            elem.text = i + "  "
        for child in elem:
            indent(child, level + 1)
        if not child.tail or not child.tail.strip():
            child.tail = i
    if level and (not elem.tail or not elem.tail.strip()):
        elem.tail = i

# 💾 Save orders
def save_order(item_name, quantity, status):
    file_name = "orders.xml"

    if not os.path.exists(file_name):
        root = ET.Element("Orders")
        tree = ET.ElementTree(root)
        tree.write(file_name)

    tree = ET.parse(file_name)
    root = tree.getroot()

    order = ET.SubElement(root, "Order")
    ET.SubElement(order, "ItemName").text = item_name
    ET.SubElement(order, "Quantity").text = str(quantity)
    ET.SubElement(order, "Status").text = status

    indent(root)
    tree.write(file_name)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/place_order', methods=['POST'])
def place_order():
    xml_data = request.data
    root = ET.fromstring(xml_data)

    item_name = root.find('ItemName').text
    quantity = int(root.find('Quantity').text)

    # ☕ Coffee shop prices (in PHP for example)
    prices = {
        'Espresso': 120,
        'Cappuccino': 150,
        'Latte': 140,
        'Croissant': 90,
        'Blueberry Muffin': 110
    }

    total = prices.get(item_name, 0) * quantity

    # 📦 Call Inventory Service
    inv_res = requests.post(
        INVENTORY_URL,
        data=xml_data,
        headers={'Content-Type': 'application/xml'}
    )
    inv_root = ET.fromstring(inv_res.content)

    if inv_root.find('Status').text != 'Success':
        save_order(item_name, quantity, "Failed")
        return Response(inv_res.content, mimetype='application/xml')

    # 💳 Call Payment Service
    payment_xml = ET.Element('Payment')
    ET.SubElement(payment_xml, 'Amount').text = str(total)

    pay_res = requests.post(
        PAYMENT_URL,
        data=ET.tostring(payment_xml),
        headers={'Content-Type': 'application/xml'}
    )

    pay_root = ET.fromstring(pay_res.content)

    if pay_root.find('Status').text == 'Success':
        save_order(item_name, quantity, "Success")
    else:
        save_order(item_name, quantity, "Failed")

    return Response(pay_res.content, mimetype='application/xml')

if __name__ == '__main__':
    app.run(port=5000)