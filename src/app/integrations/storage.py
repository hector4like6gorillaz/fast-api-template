from minio import Minio

from app.core.settings import Settings


class StorageService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = None

    async def start(self):
        if self.settings.STORAGE_PROVIDER != "minio":
            raise Exception("Storage provider not supported")

        self.client = Minio(
            self.settings.MINIO_ENDPOINT,
            access_key=self.settings.MINIO_ACCESS_KEY,
            secret_key=self.settings.MINIO_SECRET_KEY,
            secure=self.settings.MINIO_SECURE,
        )

        # Crear bucket si no existe
        found = self.client.bucket_exists(self.settings.STORAGE_BUCKET)
        if not found:
            self.client.make_bucket(self.settings.STORAGE_BUCKET)

    async def check(self):
        try:
            return self.client.bucket_exists(self.settings.STORAGE_BUCKET)
        except Exception:
            return False

    async def shutdown(self):
        pass

    # -------------------------
    # 🔥 FUNCIONES REALES
    # -------------------------

    async def upload_file(self, object_name: str, file_path: str):
        self.client.fput_object(
            self.settings.STORAGE_BUCKET,
            object_name,
            file_path,
        )

    async def list_files(self, prefix: str):
        objects = self.client.list_objects(
            self.settings.STORAGE_BUCKET,
            prefix=prefix,
            recursive=True,
        )
        return [obj.object_name for obj in objects]
