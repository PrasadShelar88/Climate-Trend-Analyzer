from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.append(str(BASE_DIR))

from app.data_utils import generate_synthetic_dataset

if __name__ == '__main__':
    df = generate_synthetic_dataset()
    print(f'Synthetic dataset generated: {len(df)} records')
