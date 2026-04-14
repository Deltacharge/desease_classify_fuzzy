"""
Application Configuration
=========================
Central configuration for the Disease Diagnosis System.
"""

import os

# Base directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)

# Database
DATABASE_PATH = os.path.join(BASE_DIR, 'diagnosis.db')

# JWT Configuration
SECRET_KEY = os.environ.get('SECRET_KEY', 'fuzzy-diagnosis-secret-key-change-in-production')
ALGORITHM = 'HS256'
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours

# API Configuration
API_PREFIX = '/api'
CORS_ORIGINS = ['*']  # Allow all for development

# Frontend path
FRONTEND_DIR = os.path.join(PROJECT_DIR, 'frontend')
