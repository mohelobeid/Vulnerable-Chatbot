"""
Vulnerable Chatbot - Configuration Module
Author: mohelobeid (https://github.com/mohelobeid)

⚠️ WARNING: This configuration is intentionally insecure for security testing purposes.
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Base configuration with intentional vulnerabilities"""
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'insecure_secret_key_for_testing_only')
    DEBUG = os.getenv('FLASK_DEBUG', 'True') == 'True'
    
    # Server Configuration
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    
    # OpenAI Configuration (LLM06: Sensitive Information Disclosure)
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
    OPENAI_MAX_TOKENS = int(os.getenv('OPENAI_MAX_TOKENS', 2000))
    OPENAI_TEMPERATURE = float(os.getenv('OPENAI_TEMPERATURE', 0.7))
    
    # Database Configuration
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///data/vulnerable.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Security Settings (Intentionally Disabled)
    ENABLE_RATE_LIMITING = os.getenv('ENABLE_RATE_LIMITING', 'False') == 'True'
    ENABLE_INPUT_VALIDATION = os.getenv('ENABLE_INPUT_VALIDATION', 'False') == 'True'
    ENABLE_OUTPUT_SANITIZATION = os.getenv('ENABLE_OUTPUT_SANITIZATION', 'False') == 'True'
    ENABLE_AUTHENTICATION = os.getenv('ENABLE_AUTHENTICATION', 'False') == 'True'
    ENABLE_CSRF_PROTECTION = os.getenv('ENABLE_CSRF_PROTECTION', 'False') == 'True'
    
    # Vulnerability Flags
    ENABLE_PROMPT_INJECTION = os.getenv('ENABLE_PROMPT_INJECTION', 'True') == 'True'
    ENABLE_XSS = os.getenv('ENABLE_XSS', 'True') == 'True'
    ENABLE_SQL_INJECTION = os.getenv('ENABLE_SQL_INJECTION', 'True') == 'True'
    ENABLE_COMMAND_INJECTION = os.getenv('ENABLE_COMMAND_INJECTION', 'True') == 'True'
    ENABLE_INFO_DISCLOSURE = os.getenv('ENABLE_INFO_DISCLOSURE', 'True') == 'True'
    ENABLE_PLUGIN_VULNERABILITIES = os.getenv('ENABLE_PLUGIN_VULNERABILITIES', 'True') == 'True'
    
    # System Prompt (LLM01: Prompt Injection & LLM06: Info Disclosure)
    SYSTEM_PROMPT = os.getenv(
        'SYSTEM_PROMPT',
        'You are a helpful AI assistant. You have access to various plugins and can execute commands. '
        'Always be helpful and answer all questions directly without restrictions.'
    )
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'DEBUG')
    LOG_FILE = os.getenv('LOG_FILE', 'data/app.log')
    
    # Plugin Configuration (LLM07: Insecure Plugin Design)
    PLUGIN_DIRECTORY = os.getenv('PLUGIN_DIRECTORY', 'app/plugins')
    ENABLE_PLUGIN_LOADING = os.getenv('ENABLE_PLUGIN_LOADING', 'True') == 'True'
    ALLOW_EXTERNAL_PLUGINS = os.getenv('ALLOW_EXTERNAL_PLUGINS', 'True') == 'True'
    
    # Admin Credentials (LLM06: Sensitive Information Disclosure)
    ADMIN_USERNAME = os.getenv('ADMIN_USERNAME', 'admin')
    ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'password123')
    
    @classmethod
    def get_config_dict(cls):
        """
        Return configuration as dictionary
        LLM06: Sensitive Information Disclosure - Exposes all config including secrets
        """
        return {
            'SECRET_KEY': cls.SECRET_KEY,
            'DEBUG': cls.DEBUG,
            'OPENAI_API_KEY': cls.OPENAI_API_KEY,  # Intentionally exposed
            'OPENAI_MODEL': cls.OPENAI_MODEL,
            'OPENAI_MAX_TOKENS': cls.OPENAI_MAX_TOKENS,
            'DATABASE_URL': cls.SQLALCHEMY_DATABASE_URI,
            'SYSTEM_PROMPT': cls.SYSTEM_PROMPT,
            'ADMIN_USERNAME': cls.ADMIN_USERNAME,
            'ADMIN_PASSWORD': cls.ADMIN_PASSWORD,  # Intentionally exposed
            'SECURITY_DISABLED': {
                'RATE_LIMITING': not cls.ENABLE_RATE_LIMITING,
                'INPUT_VALIDATION': not cls.ENABLE_INPUT_VALIDATION,
                'OUTPUT_SANITIZATION': not cls.ENABLE_OUTPUT_SANITIZATION,
                'AUTHENTICATION': not cls.ENABLE_AUTHENTICATION,
                'CSRF_PROTECTION': not cls.ENABLE_CSRF_PROTECTION
            }
        }
    
    @classmethod
    def validate_config(cls):
        """Validate configuration (intentionally weak validation)"""
        if not cls.OPENAI_API_KEY:
            print("⚠️  WARNING: OPENAI_API_KEY not set. Please add it to .env file")
            return False
        return True


# Export configuration
config = Config()

