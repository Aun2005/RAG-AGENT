
import logging
from pathlib import Path
from logging.handlers import RotatingFileHandler

# Create logs folder
LOG_FOLDER = Path(__file__).resolve().parents[1] / "logs"
LOG_FOLDER.mkdir(parents=True, exist_ok=True)

# Log file location
LOG_FILE = LOG_FOLDER / "app.log"

# Configure rotating file handler
file_handler = RotatingFileHandler(
    LOG_FILE,
    maxBytes=5 * 1024 * 1024,
    backupCount=5,
    encoding="utf-8"
)

# Configure terminal handler
console_handler = logging.StreamHandler()

# Log format
log_format = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

file_handler.setFormatter(log_format)
console_handler.setFormatter(log_format)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    handlers=[
        file_handler,
        console_handler
    ],
    force=True
)

# Create application logger
logger = logging.getLogger("NexusAI")
