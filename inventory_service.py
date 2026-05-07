from flask import Flask, request, Response
import xml.etree.ElementTree as ET

app = Flask(__name__)

# ☕ Coffee shop inventory
inventory = {
    'Espresso': 20,
    'Cappuccino': 15,
    'Latte': 18,
    'Croissant': 10,
    'Blueberry Muffin': 8
}

@app.route('/update_inventory', methods=['POST'])
def update_inventory():
    xml_data = request.data
    root = ET.fromstring(xml_data)

    item_name = root.find('ItemName').text
    quantity = int(root.find('Quantity').text)

    response = ET.Element('OrderResponse')

    if item_name in inventory and inventory[item_name] >= quantity:
        inventory[item_name] -= quantity
        ET.SubElement(response, 'Status').text = 'Success'
        ET.SubElement(response, 'Item').text = item_name
        ET.SubElement(response, 'RemainingStock').text = str(inventory[item_name])
    else:
        ET.SubElement(response, 'Status').text = 'Failed'
        ET.SubElement(response, 'Message').text = 'Item unavailable or insufficient stock'

    return Response(ET.tostring(response), mimetype='application/xml')


if __name__ == '__main__':
    app.run(port=5001)