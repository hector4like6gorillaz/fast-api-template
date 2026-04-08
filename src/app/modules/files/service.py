# app/modules/files/service.py
class FilesService:
    def __init__(self, storage):
        self.storage = storage

    async def health(self):
        return {"message": "Files module working 🚀"}

    async def download_file(self, object_name: str, local_path: str):
        await self.storage.download_file(object_name, local_path)

    async def upload_file(self, object_name: str, file_path: str):
        await self.storage.upload_file(object_name, file_path)

    async def list_files(self, prefix: str):
        return await self.storage.list_files(prefix)