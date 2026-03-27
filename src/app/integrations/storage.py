class StorageService:
    def __init__(self, settings):
        self.settings = settings

    async def start(self):
        if not self.settings.CLOUDSTORAGE_ID:
            raise Exception("No Storage config")

    async def check(self):
        return True

    async def shutdown(self):
        pass