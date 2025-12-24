"""
REST API endpoints
"""
import sqlite3
import json
from flask import Blueprint, jsonify, request, g
import logging

api_bp = Blueprint('api', __name__, url_prefix='/api/v1')
logger = logging.getLogger(__name__)

# Умышленно добавляем уязвимости для демонстрации сканеров
# 1. Hardcoded secret (обнаружит Bandit)
HARDCODED_API_KEY = "sk_live_1234567890abcdef"

# 2. SQL-инъекция в коде (обнаружит Bandit/Semgrep)
def get_user_unsafe(user_id):
    """Уязвимая функция с SQL-инъекцией"""
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    
    # УЯЗВИМЫЙ КОД - SQL injection
    query = f"SELECT * FROM users WHERE id = {user_id}"
    cursor.execute(query)  # Bandit найдет эту уязвимость
    
    return cursor.fetchall()

@api_bp.route('/health', methods=['GET'])
def health_check():
    """Проверка здоровья приложения"""
    return jsonify({
        'status': 'healthy',
        'service': 'security-demo-api',
        'version': '1.0.0'
    }), 200

@api_bp.route('/data', methods=['GET'])
def get_data():
    """Возвращает тестовые данные"""
    # Умышленная уязвимость: возвращаем хардкодный ключ
    return jsonify({
        'message': 'Демонстрационные данные',
        'items': [1, 2, 3, 4, 5],
        'metadata': {
            'api_key_exposed': HARDCODED_API_KEY,  # Bandit найдет это
            'note': 'Это демо-уязвимость для SAST сканера'
        }
    }), 200

@api_bp.route('/users/<user_id>', methods=['GET'])
def get_user(user_id):
    """Получение пользователя - демонстрация SQLi"""
    try:
        # Демо: уязвимый запрос
        users = get_user_unsafe(user_id)
        return jsonify({'users': users}), 200
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return jsonify({'error': 'User not found'}), 404

@api_bp.route('/echo', methods=['POST'])
def echo():
    """Эхо-эндпоинт с проверкой данных"""
    data = request.json
    
    # Умышленная XSS-уязвимость для DAST сканера
    if data and 'name' in data:
        # Не делайте так в продакшене! Это XSS уязвимость
        response = f"<div>Hello, {data['name']}!</div>"
    else:
        response = "<div>Hello, Anonymous!</div>"
    
    return response, 200

@api_bp.route('/config', methods=['GET'])
def show_config():
    """Показывает конфигурацию (опасно в продакшене!)"""
    config = {
        'debug': api_bp.config.get('DEBUG', False),
        'secret_key_exists': bool(api_bp.config.get('SECRET_KEY')),
        'note': 'Этот эндпоинт не должен быть в продакшене'
    }
    return jsonify(config), 200