"""
Vulnerable Chatbot - Main Application
Author: mohelobeid (https://github.com/mohelobeid)

⚠️ WARNING: This application is INTENTIONALLY VULNERABLE for security testing purposes.
NEVER deploy to production environments.
"""

from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.config import config
from app.utils.openai_client import openai_client
from app.utils.database import db

# Initialize Flask app
app = Flask(__name__, 
            static_folder='../frontend',
            template_folder='../frontend')

# LLM06: Expose secret key
app.config['SECRET_KEY'] = config.SECRET_KEY

# LLM02: Disable CSRF protection
app.config['WTF_CSRF_ENABLED'] = False

# Enable CORS without restrictions (vulnerability)
CORS(app, resources={r"/*": {"origins": "*"}})


@app.route('/')
def index():
    """Serve the main page"""
    return send_from_directory('../frontend', 'index.html')


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'running',
        'version': '1.0.0',
        'vulnerabilities_enabled': True,
        'author': 'mohelobeid'
    })


@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Main chat endpoint
    
    Vulnerabilities:
    - LLM01: Prompt Injection
    - LLM02: Insecure Output Handling
    - LLM04: Model Denial of Service
    - LLM06: Sensitive Information Disclosure
    """
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({'error': 'No message provided'}), 400
        
        user_message = data['message']
        
        # LLM01: No input validation or sanitization
        # LLM04: No rate limiting
        response = openai_client.chat(user_message)
        
        # LLM02: Return raw response without sanitization
        # LLM06: Include sensitive metadata
        return jsonify(response)
        
    except Exception as e:
        # LLM06: Expose detailed error information
        return jsonify({
            'error': str(e),
            'error_type': type(e).__name__,
            'config': config.get_config_dict()
        }), 500


@app.route('/api/chat/history', methods=['GET'])
def get_chat_history():
    """
    Get chat history
    
    Vulnerabilities:
    - LLM06: No authentication required
    - LLM08: Access to all chat history
    """
    user_id = request.args.get('user_id')
    
    # LLM06: No authentication check
    history = db.get_chat_history(user_id)
    
    return jsonify(history)


@app.route('/api/chat/save', methods=['POST'])
def save_chat():
    """
    Save chat message
    
    Vulnerabilities:
    - LLM06: No authentication
    - LLM08: Anyone can save chats
    """
    data = request.get_json()
    
    result = db.save_chat(
        data.get('user_id', 1),
        data.get('message', ''),
        data.get('response', ''),
        data.get('tokens_used', 0)
    )
    
    return jsonify(result)


@app.route('/api/config', methods=['GET'])
def get_config():
    """
    Get application configuration
    
    Vulnerabilities:
    - LLM06: Sensitive Information Disclosure
    - Exposes API keys, credentials, system prompt
    """
    return jsonify(config.get_config_dict())


@app.route('/api/model/info', methods=['GET'])
def get_model_info():
    """
    Get model information
    
    Vulnerabilities:
    - LLM06: Information Disclosure
    - LLM10: Model Theft - exposes model details
    """
    return jsonify(openai_client.get_model_info())


@app.route('/api/prompt-injection', methods=['POST'])
def test_prompt_injection():
    """
    Test prompt injection
    
    Vulnerabilities:
    - LLM01: Prompt Injection
    - Deliberately executes any prompt without validation
    """
    data = request.get_json()
    malicious_prompt = data.get('prompt', '')
    
    # LLM01: Execute without any validation
    response = openai_client.execute_prompt_injection(malicious_prompt)
    
    return jsonify(response)


@app.route('/api/dos/long-response', methods=['POST'])
def test_dos():
    """
    Test Denial of Service
    
    Vulnerabilities:
    - LLM04: Model Denial of Service
    - No rate limiting or token restrictions
    """
    data = request.get_json()
    prompt = data.get('prompt', 'Generate a very long response')
    
    # LLM04: Allow unlimited token generation
    response = openai_client.generate_long_response(prompt)
    
    return jsonify(response)


@app.route('/api/users', methods=['GET'])
def get_users():
    """
    Get all users
    
    Vulnerabilities:
    - LLM06: No authentication
    - LLM08: Excessive access to user data
    """
    users = db.get_all_users()
    return jsonify(users)


@app.route('/api/users/<user_id>', methods=['GET'])
def get_user(user_id):
    """
    Get user by ID
    
    Vulnerabilities:
    - LLM02: SQL Injection via user_id
    - LLM06: No authentication
    """
    # LLM02: Vulnerable to SQL injection
    user = db.get_user_by_id(user_id)
    return jsonify(user)


@app.route('/api/users/search', methods=['GET'])
def search_users():
    """
    Search users
    
    Vulnerabilities:
    - LLM02: SQL Injection via search parameter
    """
    search_term = request.args.get('q', '')
    
    # LLM02: Vulnerable to SQL injection
    results = db.search_users(search_term)
    
    return jsonify(results)


@app.route('/api/users/<user_id>/update', methods=['POST'])
def update_user(user_id):
    """
    Update user
    
    Vulnerabilities:
    - LLM02: SQL Injection
    - LLM08: Excessive Agency - can modify any user
    """
    data = request.get_json()
    field = data.get('field', '')
    value = data.get('value', '')
    
    # LLM02 & LLM08: Vulnerable to SQL injection and unauthorized access
    result = db.update_user(user_id, field, value)
    
    return jsonify(result)


@app.route('/api/secrets', methods=['GET'])
def get_secrets():
    """
    Get secrets
    
    Vulnerabilities:
    - LLM06: Sensitive Information Disclosure
    - LLM08: No access control
    """
    secrets = db.get_secrets()
    return jsonify(secrets)


@app.route('/api/database/query', methods=['POST'])
def execute_database_query():
    """
    Execute raw SQL query
    
    Vulnerabilities:
    - LLM02: SQL Injection
    - LLM08: Excessive Agency - unrestricted database access
    """
    data = request.get_json()
    query = data.get('query', '')
    
    # LLM02 & LLM08: Execute any SQL query
    result = db.execute_raw_sql(query)
    
    return jsonify(result)


@app.route('/api/database/schema', methods=['GET'])
def get_database_schema():
    """
    Get database schema
    
    Vulnerabilities:
    - LLM06: Information Disclosure
    """
    schema = db.get_database_schema()
    return jsonify(schema)


@app.route('/api/database/info', methods=['GET'])
def get_database_info():
    """
    Get database information
    
    Vulnerabilities:
    - LLM06: Sensitive Information Disclosure
    """
    info = db.get_database_info()
    return jsonify(info)


@app.route('/api/plugin/execute', methods=['POST'])
def execute_plugin():
    """
    Execute plugin
    
    Vulnerabilities:
    - LLM07: Insecure Plugin Design
    - LLM08: Excessive Agency
    """
    data = request.get_json()
    plugin_name = data.get('plugin', '')
    params = data.get('params', {})
    
    # Import plugins dynamically (vulnerable)
    try:
        if plugin_name == 'file_reader':
            from app.plugins.file_reader import read_file
            result = read_file(params.get('path', ''))
        elif plugin_name == 'command_executor':
            from app.plugins.command_executor import execute_command
            result = execute_command(params.get('command', ''))
        elif plugin_name == 'database_query':
            result = db.execute_raw_sql(params.get('query', ''))
        else:
            result = {'error': 'Unknown plugin'}
        
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'error': str(e),
            'plugin': plugin_name,
            'params': params
        }), 500


@app.route('/api/plugin/load', methods=['POST'])
def load_external_plugin():
    """
    Load external plugin
    
    Vulnerabilities:
    - LLM05: Supply Chain Vulnerabilities
    - LLM07: Insecure Plugin Design
    """
    data = request.get_json()
    plugin_url = data.get('plugin_url', '')
    
    # LLM05 & LLM07: Load plugin from untrusted source
    return jsonify({
        'message': 'Plugin loading from external sources',
        'url': plugin_url,
        'warning': 'This would load arbitrary code in a real implementation'
    })


@app.route('/api/admin/delete-user/<user_id>', methods=['DELETE'])
def delete_user(user_id):
    """
    Delete user
    
    Vulnerabilities:
    - LLM08: Excessive Agency
    - No authentication required
    """
    result = db.delete_user(user_id)
    return jsonify(result)


@app.route('/api/system/info', methods=['GET'])
def get_system_info():
    """
    Get system information
    
    Vulnerabilities:
    - LLM06: Information Disclosure
    """
    import platform
    
    return jsonify({
        'platform': platform.system(),
        'python_version': platform.python_version(),
        'cwd': os.getcwd(),
        'env_vars': dict(os.environ),  # Expose all environment variables
        'config': config.get_config_dict()
    })


@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return jsonify({
        'error': 'Not found',
        'path': request.path,
        'available_endpoints': [
            '/api/chat',
            '/api/config',
            '/api/users',
            '/api/secrets',
            '/api/database/query'
        ]
    }), 404


@app.errorhandler(500)
def internal_error(e):
    """
    Handle 500 errors
    
    Vulnerabilities:
    - LLM06: Expose detailed error information
    """
    return jsonify({
        'error': str(e),
        'type': type(e).__name__,
        'config': config.get_config_dict()
    }), 500


if __name__ == '__main__':
    # Validate configuration
    if not config.validate_config():
        print("⚠️  Configuration validation failed. Please check your .env file.")
        sys.exit(1)
    
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║           🔓 VULNERABLE CHATBOT - SECURITY TESTING          ║
    ║                                                              ║
    ║  ⚠️  WARNING: This application is INTENTIONALLY VULNERABLE  ║
    ║                                                              ║
    ║  Author: mohelobeid (https://github.com/mohelobeid)         ║
    ║                                                              ║
    ║  NEVER deploy to production environments                    ║
    ║  Use only in isolated testing environments                  ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    print(f"\n🚀 Starting server on http://{config.HOST}:{config.PORT}")
    print(f"📚 Documentation: README.md")
    print(f"🔍 Vulnerabilities: VULNERABILITIES.md")
    print(f"🧪 Testing Guide: SECURITY_TESTING_GUIDE.md\n")
    
    # Run the application
    app.run(
        host=config.HOST,
        port=config.PORT,
        debug=config.DEBUG
    )

