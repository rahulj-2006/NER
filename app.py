from flask import Flask, render_template, request, jsonify
import os
from ner_engine import NEREngine
from utils.preprocessing import clean_text

app = Flask(__name__)

# Initialize engine
engine = NEREngine()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/extract', methods=['POST'])
def extract():
    text = ""
    # Check if text is in form or file
    if 'file' in request.files and request.files['file'].filename != '':
        file = request.files['file']
        text = file.read().decode('utf-8')
    elif 'text' in request.form:
        text = request.form['text']
    elif request.is_json:
        data = request.get_json()
        text = data.get('text', '')

    if not text:
        return jsonify({"error": "No text provided"}), 400

    text = clean_text(text)
    results = engine.process_text(text)
    return jsonify(results)

@app.route('/result', methods=['POST'])
def result():
    text = request.form.get('text', '')
    if not text:
        return "No text provided", 400
    results = engine.process_text(text)
    return render_template('result.html', results=results)

@app.route('/sample')
def get_sample():
    sample_path = os.path.join('data', 'sample_news.txt')
    if os.path.exists(sample_path):
        with open(sample_path, 'r', encoding='utf-8') as f:
            return jsonify({"text": f.read()})
    return jsonify({"text": "No sample text found."}), 404

if __name__ == '__main__':
    app.run(debug=True, port=5000)
