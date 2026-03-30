"""
断言处理器
负责执行各种类型的断言
"""
from typing import Any, Optional
import re
import json


class AssertError(Exception):
    """断言失败异常"""
    pass


class AssertionHandler:
    """断言处理器"""

    def __init__(self):
        pass

    def assert_equal(self, expected: Any, actual: Any, message: Optional[str] = None) -> bool:
        """相等断言"""
        if expected != actual:
            msg = message or f"Expected: {expected}, Actual: {actual}"
            raise AssertError(msg)
        return True

    def assert_contains(self, expected: Any, actual: Any, message: Optional[str] = None) -> bool:
        """包含断言"""
        actual_str = str(actual)
        expected_str = str(expected)
        if expected_str not in actual_str:
            msg = message or f"Expected contains: {expected_str}, Actual: {actual_str}"
            raise AssertError(msg)
        return True

    def assert_status_code(self, expected: int, actual: int, message: Optional[str] = None) -> bool:
        """状态码断言"""
        if expected != actual:
            msg = message or f"Expected status code: {expected}, Actual: {actual}"
            raise AssertError(msg)
        return True

    def assert_jsonpath(self, expected: Any, actual: Any, message: Optional[str] = None) -> bool:
        """JSONPath 断言 - 支持精确匹配和包含"""
        actual_str = str(actual) if actual is not None else ''
        expected_str = str(expected)
        # 支持包含匹配
        if expected_str in actual_str:
            return True
        if expected != actual:
            msg = message or f"Expected: {expected}, Actual (jsonpath): {actual}"
            raise AssertError(msg)
        return True

    def assert_regex(self, expected: str, actual: str, message: Optional[str] = None) -> bool:
        """正则表达式断言"""
        if not re.search(expected, actual):
            msg = message or f"Regex pattern not match: {expected}, Actual: {actual}"
            raise AssertError(msg)
        return True

    def assert_json_equal(self, expected: Any, actual: Any, message: Optional[str] = None) -> bool:
        """JSON 相等断言"""
        # 先尝试解析为 JSON
        if isinstance(actual, str):
            try:
                actual = json.loads(actual)
            except (json.JSONDecodeError, ValueError):
                pass
        if isinstance(expected, str):
            try:
                expected = json.loads(expected)
            except (json.JSONDecodeError, ValueError):
                pass

        if expected != actual:
            msg = message or f"Expected JSON: {expected}, Actual JSON: {actual}"
            raise AssertError(msg)
        return True

    def execute(self, assert_item: dict, context: dict) -> bool:
        """执行单个断言"""
        assert_type = assert_item.get('type', '').lower()
        expected = assert_item.get('expected')
        actual = assert_item.get('actual')
        message = assert_item.get('message')

        # 解析 actual 中的变量
        if isinstance(actual, str):
            actual = self._resolve_actual(actual, context)

        # 解析 expected 中的变量
        if isinstance(expected, str):
            expected = self._resolve_var(expected, context)

        handlers = {
            'status_code': self.assert_status_code,
            'contains': self.assert_contains,
            'equals': self.assert_equal,
            'jsonpath': self.assert_jsonpath,
            'regex': self.assert_regex,
            'json': self.assert_json_equal,
        }

        handler = handlers.get(assert_type)
        if not handler:
            raise AssertError(f"Unknown assert type: {assert_type}")

        return handler(expected, actual, message)

    def _resolve_actual(self, actual: str, context: dict) -> Any:
        """解析 actual 值"""
        actual = actual.strip()

        # 内置变量映射
        if actual == '${status_code}':
            return context.get('status_code')
        elif actual == '${response_text}':
            return context.get('text')
        elif actual == '${response_json}':
            return context.get('json')
        elif actual == '${response_headers}':
            return context.get('headers')

        # JSONPath 提取
        if actual.startswith('$.'):
            from framework.http_client import extract_jsonpath
            json_data = context.get('json') or context.get('text')
            return extract_jsonpath(json_data, actual)

        return actual

    def _resolve_var(self, value: str, context: dict) -> Any:
        """解析变量"""
        return value  # 简化处理，实际可以用 loader 中的函数