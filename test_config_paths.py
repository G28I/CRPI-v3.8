import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path('crpi_v38').resolve()))

from src.config import RAW_DATA_PATHS

for k, v in RAW_DATA_PATHS.items():
    p = Path(v)
    print(f"{k}: path='{v}', exists={p.exists()}")
