# app.py
import os
import json
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Пути к файлам данных
DATA1_FILE = 'data1.json'
DATA2_FILE = 'data2.json'

# Начальные данные, если файлы не существуют
INITIAL_DATA1 = {"RunTime": "01:40:24", "Sleep_count": "26", "Current_State": "Off"}
INITIAL_DATA2 = {"State": "OFF", "Add": "First"}

def load_json(file_path, default_data):
    """Загружает JSON из файла, если файл отсутствует — создаёт с default_data."""
    if not os.path.exists(file_path):
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(default_data, f, ensure_ascii=False, indent=4)
        return default_data
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_json(file_path, data):
    """Сохраняет данные в JSON файл."""
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# Загружаем данные при старте (или создаём файлы)
data1 = load_json(DATA1_FILE, INITIAL_DATA1)
data2 = load_json(DATA2_FILE, INITIAL_DATA2)

# Маршрут для главной страницы
@app.route('/')
def index():
    return render_template('index.html')

# API для получения первого JSON
@app.route('/api/data1', methods=['GET'])
def get_data1():
    return jsonify(load_json(DATA1_FILE, INITIAL_DATA1))

# API для получения второго JSON
@app.route('/api/data2', methods=['GET'])
def get_data2():
    return jsonify(load_json(DATA2_FILE, INITIAL_DATA2))

# API для обновления ключа во втором JSON
@app.route('/api/update', methods=['POST'])
def update_data2():
    """Ожидает JSON вида {"key": "State", "value": "ON"} или {"key": "Add", "value": "Second"}."""
    data = request.get_json()
    if not data or 'key' not in data or 'value' not in data:
        return jsonify({'error': 'Invalid request'}), 400

    key = data['key']
    value = data['value']

    # Загружаем актуальные данные из файла (на случай параллельных изменений)
    current_data = load_json(DATA2_FILE, INITIAL_DATA2)

    if key not in current_data:
        return jsonify({'error': f'Key "{key}" not found'}), 400

    # Обновляем значение
    current_data[key] = value
    save_json(DATA2_FILE, current_data)

    return jsonify(current_data)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)