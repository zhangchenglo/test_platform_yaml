"""
全局变量管理器
用于存储和传递接口间的数据，如 cookie、session、token 等
"""
from typing import Any, Dict, Optional
import threading


class GlobalVars:
    """全局变量管理器（线程安全）"""

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._vars = {}
        return cls._instance

    def set(self, key: str, value: Any):
        """设置变量"""
        self._vars[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        """获取变量"""
        return self._vars.get(key, default)

    def delete(self, key: str):
        """删除变量"""
        self._vars.pop(key, None)

    def clear(self):
        """清空所有变量"""
        self._vars.clear()

    def all(self) -> Dict[str, Any]:
        """获取所有变量"""
        return self._vars.copy()

    def update(self, data: Dict[str, Any]):
        """批量更新变量"""
        self._vars.update(data)


# 全局实例
global_vars = GlobalVars()


def save_response_to_vars(response: Dict, save_config: list):
    """从响应中保存变量
    save_config 格式:
    [
        {"key": "token", "from": "headers", "path": "Authorization"},
        {"key": "cookie", "from": "cookies", "path": "session_id"},
        {"key": "user_id", "from": "json", "path": "$.data.user_id"},
    ]
    """
    if not save_config:
        return

    for item in save_config:
        key = item.get('key')
        from_field = item.get('from', 'json')
        path = item.get('path', '')

        if from_field == 'headers':
            value = response.get('headers', {}).get(path)
        elif from_field == 'cookies':
            value = response.get('cookies', {}).get(path)
        elif from_field == 'json':
            # 支持 jsonpath
            if path.startswith('$.'):
                from framework.http_client import extract_jsonpath
                value = extract_jsonpath(response.get('json'), path)
            else:
                value = response.get('json', {}).get(path)
        elif from_field == 'text':
            value = response.get('text')
        elif from_field == 'status_code':
            value = response.get('status_code')
        else:
            value = response.get(from_field)

        if key and value is not None:
            global_vars.set(key, value)


# 快捷函数
def set_var(key: str, value: Any):
    """设置全局变量"""
    global_vars.set(key, value)


def get_var(key: str, default: Any = None) -> Any:
    """获取全局变量"""
    return global_vars.get(key, default)


def clear_vars():
    """清空变量"""
    global_vars.clear()