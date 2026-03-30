"""
HTTP 请求处理器
负责发送 HTTP 请求并处理响应
"""
import requests
from typing import Any, Dict, Optional
from requests.exceptions import RequestException, Timeout


class HttpClient:
    """HTTP 请求客户端"""

    def __init__(self, timeout: int = 30):
        self.timeout = timeout
        self.session = requests.Session()

    def request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict] = None,
        params: Optional[Dict] = None,
        json: Optional[Dict] = None,
        data: Optional[Dict] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """发送 HTTP 请求"""
        try:
            response = self.session.request(
                method=method.upper(),
                url=url,
                headers=headers,
                params=params,
                json=json,
                data=data,
                timeout=self.timeout,
                **kwargs
            )
            return {
                'status_code': response.status_code,
                'headers': dict(response.headers),
                'text': response.text,
                'json': response.json() if response.content else None,
                'cookies': dict(response.cookies),
                'elapsed': response.elapsed.total_seconds(),
                'response': response  # 保留原始响应对象
            }
        except Timeout as e:
            return {
                'status_code': 0,
                'text': str(e),
                'json': None,
                'error': f'Request timeout: {e}'
            }
        except RequestException as e:
            return {
                'status_code': 0,
                'text': str(e),
                'json': None,
                'error': f'Request error: {e}'
            }

    def close(self):
        """关闭会话"""
        self.session.close()


def extract_jsonpath(data: Any, path: str) -> Any:
    """提取 JSONPath 数据"""
    try:
        # 确保 data 是字典
        if data is None:
            return None
        from jsonpath_ng import parse
        expr = parse(path)
        result = expr.find(data)
        # find() 返回列表
        if isinstance(result, list) and len(result) > 0:
            return result[0].value
        elif hasattr(result, 'value'):
            return result.value
        return result
    except Exception as e:
        print(f"JSONPath extract error: {e}")
        return None