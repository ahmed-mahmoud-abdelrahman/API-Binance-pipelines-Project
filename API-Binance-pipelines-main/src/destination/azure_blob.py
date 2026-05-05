import os
import pandas as pd
from datetime import datetime
from azure.storage.blob import BlobServiceClient
from azure.core.exceptions import ResourceExistsError


class AzureBlobLoad:
    def __init__(self, path, data_path: str, azure_path: str, symbol: str):
        self.data_path = path / data_path
        self.azure_path = azure_path.rstrip("/")
        self.symbol = symbol

    def get_data(self):
        self.df: pd.DataFrame = pd.read_csv(self.data_path)
        self.date_time: datetime = pd.to_datetime(self.df["datetime"]).max()
        self.date_str: str = self.date_time.strftime("%Y-%m-%d")
        self.ts: str = str(int(self.date_time.timestamp() * 1000))
        dt = self.date_time.strftime("%Y-%m-%d %H:%M:%S.%f")
        print(f"START LOADING AT {dt}")

    def _storage_options(self) -> dict:
        account_name = os.getenv("AZURE_STORAGE_ACCOUNT_NAME")
        account_key = os.getenv("AZURE_STORAGE_ACCOUNT_KEY")
        if account_name and account_key and account_name.strip() and account_key.strip():
            return {"account_name": account_name.strip(), "account_key": account_key.strip()}

        conn = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
        if conn and conn.strip():
            return {"connection_string": conn.strip()}

        # Fall back to anonymous/options-less; will fail with a clear error from adlfs
        return {}

    def _container_name(self) -> str:
        if not self.azure_path.startswith("az://"):
            raise ValueError(f"Invalid Azure path format: {self.azure_path}. Expected az://<container>")
        container = self.azure_path.replace("az://", "", 1).split("/", 1)[0].strip()
        if not container:
            raise ValueError(f"Container name is missing in azure_path: {self.azure_path}")
        return container

    def _blob_service_client(self):
        conn = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
        if conn and conn.strip():
            return BlobServiceClient.from_connection_string(conn.strip())

        account_name = os.getenv("AZURE_STORAGE_ACCOUNT_NAME")
        account_key = os.getenv("AZURE_STORAGE_ACCOUNT_KEY")
        if account_name and account_key and account_name.strip() and account_key.strip():
            account_url = f"https://{account_name.strip()}.blob.core.windows.net"
            return BlobServiceClient(account_url=account_url, credential=account_key.strip())

        raise ValueError(
            "Missing Azure credentials. Set either AZURE_STORAGE_CONNECTION_STRING "
            "or AZURE_STORAGE_ACCOUNT_NAME + AZURE_STORAGE_ACCOUNT_KEY."
        )

    def _ensure_container_exists(self):
        container = self._container_name()
        service = self._blob_service_client()
        container_client = service.get_container_client(container)
        try:
            container_client.create_container()
            print(f"CREATED CONTAINER: {container}")
        except ResourceExistsError:
            print(f"CONTAINER EXISTS: {container}")

    def load_to_azure(self):
        self._ensure_container_exists()
        path = f"{self.azure_path}/{self.date_str}/{self.symbol}_{self.ts}.parquet"
        self.df.to_parquet(path, engine="pyarrow", storage_options=self._storage_options())
        print(f"LOAD TO {path} SUCCEEDED")

