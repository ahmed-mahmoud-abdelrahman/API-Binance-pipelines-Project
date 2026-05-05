from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.destination.azure_blob import AzureBlobLoad
import yaml
from src.utils.utils import get_base_dir

BASE_DIR = get_base_dir()
config_path = BASE_DIR / "config" / "config.yaml"

symbol = "BTCUSDT"
with open(config_path, "r") as f:
    config = yaml.safe_load(f)

transform_path = config["pipelines"][symbol]["transform_path"]
azure_path = config["pipelines"][symbol]["azure_path"]


def main():
    process = AzureBlobLoad(BASE_DIR, transform_path, azure_path, symbol)
    process.get_data()
    process.load_to_azure()


if __name__ == "__main__":
    print(f"START LOADING: {symbol}")
    main()
    print("LOAD SUCCEEDED")

