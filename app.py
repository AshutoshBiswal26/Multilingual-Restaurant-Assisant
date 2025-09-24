from flask import Flask, render_template, request, jsonify
from maitred_ai import MaitreDAI
import json

app = Flask(__name__)
assistant = MaitreDAI(staff_language="en")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/process', methods=['POST'])
def process_order():
    data = request.get_json()
    text = data.get('text', '')
    intent = data.get('intent', None)
    
    if not text:
        return jsonify({'error': 'No text provided'}), 400
    
    try:
        result = assistant.process_request(text, intent)
        return jsonify({'result': json.loads(result)})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)