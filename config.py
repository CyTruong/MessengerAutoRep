"""
Configuration module for Facebook Messenger Webhook
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Base configuration"""
    
    # Facebook App Configuration
    VERIFY_TOKEN = os.getenv('VERIFY_TOKEN', 'your_verify_token_here')
    PAGE_ACCESS_TOKEN = os.getenv('PAGE_ACCESS_TOKEN', 'your_page_access_token_here')
    APP_SECRET = os.getenv('APP_SECRET', 'your_app_secret_here')
    
    # Server Configuration
    PORT = int(os.getenv('PORT', 5000))
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    HOST = os.getenv('HOST', '0.0.0.0')
    
    # Facebook API Configuration
    FACEBOOK_API_VERSION = os.getenv('FACEBOOK_API_VERSION', 'v17.0')
    FACEBOOK_API_URL = f'https://graph.facebook.com/{FACEBOOK_API_VERSION}/me/messages'
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    # Database Configuration (optional)
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///messages.db')


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}