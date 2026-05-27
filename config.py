"""Configuration management for Email Drafter Agent."""

import os
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# API Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o")

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", "logs/email_drafter.log")

# Application Configuration
APP_TITLE = "Email Drafter Agent"
APP_DESCRIPTION = "An AI-powered email drafting assistant using LangChain and LangGraph"
MAX_RETRIES = 3
TIMEOUT_SECONDS = 30

# File Configuration
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "drafts")
ALLOWED_EXTENSIONS = [".txt", ".md", ".html"]

# Create output directory if it doesn't exist
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs("logs", exist_ok=True)

# Setup logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Validation
if not OPENAI_API_KEY:
    logger.warning("OPENAI_API_KEY not found in environment variables. Please set it in .env file.")

def validate_config():
    """Validate that all required configuration is present."""
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY must be set in .env file")
    return True
