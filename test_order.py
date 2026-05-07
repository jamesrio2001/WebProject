import requests
import xml.etree.ElementTree as ET

# 📝 Create an order for coffee items
order = ET.Element('Order')
ET.SubElement(order, 'ItemName').text = 'Latte'
ET.SubElement(order, 'Quantity').text = '2'

# 🔗 Send the order to your Flask coffee shop server
response = requests.post(
    'http://127.0.0.1:5000/place_order',
    data=ET.tostring(order),
    headers={'Content-Type': 'application/xml'}
)

# 📄 Print server response
print(response.text)