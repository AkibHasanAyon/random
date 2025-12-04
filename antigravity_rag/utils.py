import os
import logging
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("antigravity_rag")

def get_env_var(name: str, default: str = None) -> str:
    value = os.getenv(name, default)
    if value is None:
        logger.warning(f"Environment variable {name} not set.")
    return value

# Retry decorator for network calls
def network_retry():
    return retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        reraise=True
    )
