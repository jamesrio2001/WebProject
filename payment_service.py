from flask import Flask, request, Response
import xml.etree.ElementTree as ET

app = Flask(__name__)

@app.route('/process_payment', methods=['POST'])
def process_payment():
    xml_data = request.data
    root = ET.fromstring(xml_data)

    # Read the payment amount
    amount = float(root.find('Amount').text)

    # Prepare XML response
    response = ET.Element('PaymentResponse')

    # 💰 Coffee shop logic: any positive amount is valid
    if amount > 0:
        ET.SubElement(response, 'Status').text = 'Success'
    else:
        ET.SubElement(response, 'Status').text = 'Failed'
        ET.SubElement(response, 'Message').text = 'Invalid payment amount'

    return Response(ET.tostring(response), mimetype='application/xml')

if __name__ == '__main__':
    app.run(port=5002)