import requests
from config.settings import settings

class NexusApiService:
    def __init__(self):
        self.base_url = settings.API_URL

    def call(self, method, path, data=None):
        url = f"{self.base_url}{path}"
        try:
            if method == "POST": return requests.post(url, json=data)
            if method == "PUT": return requests.put(url, json=data)
            if method == "DELETE": return requests.delete(url)
            return requests.get(url).json()
        except: return None

nexus_api = NexusApiService()