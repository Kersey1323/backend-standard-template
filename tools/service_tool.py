import requests

class ServiceTool():
    def __init__(self, url, router="/", method="GET", headers=None, params=None, data=None, json=None, files=None):
        self.method = method
        self.url = url
        self.router = router
        self.headers = headers
        self.params = params
        self.data = data
        self.json = json
        self.files = files

    def process(self):
        try:
            # 拼接完整 URL，避免双斜杠
            full_url = self.url.rstrip('/') + '/' + self.router.lstrip('/')
            response = requests.request(
                method=self.method,
                url=full_url,
                headers=self.headers,
                params=self.params,
                data=self.data,
                json=self.json,
                files=self.files
            )
            response.raise_for_status()  # 检查 HTTP 状态码
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"请求失败: {e}")
            return None
    

if __name__ == "__main__":
    url = "https://file-desensitization.dev.azshentong.com"
    router = "/api/process/manual/adjust"
    method = "POST"
    payload = {
    "task_id": "66654962"
    }
    service = ServiceTool(url=url, router=router, method=method, json=payload)
    response = service.process()
    print(response)





