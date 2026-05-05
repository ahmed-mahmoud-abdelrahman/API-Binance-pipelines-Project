from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.processing.process import PROCESS
import yaml 
from src.utils.utils import get_base_dir

BASE_DIR = get_base_dir()

config_path = BASE_DIR / "config" / "config.yaml"
schema_path = BASE_DIR / "config" / "schema.yaml"

symbol = "BTCUSDT"
with open(config_path,'r') as f:
    config = yaml.safe_load(f)

with open(schema_path,'r') as f:
    schema = yaml.safe_load(f)

raw_path = config['pipelines'][symbol]['raw_path']
transform_path = config['pipelines'][symbol]['transform_path']


def main():
    process = PROCESS(symbol=symbol,config = schema,path=BASE_DIR,raw_path=raw_path,transform_path=transform_path)
    process.cast_dtypes()
    process.rename_columns()
    process.transform()
    process.save_tmp()


if __name__ == "__main__":
    print(f"START TRANSFORM: {symbol}")
    main()
    print("TRANSFORM SUCCEEDED")
