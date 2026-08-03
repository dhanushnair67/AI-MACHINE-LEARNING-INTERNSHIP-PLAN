import sys
import os

# Add parent directory to sys.path so modules like 'backend' and 'seed_data' are resolvable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app import app
