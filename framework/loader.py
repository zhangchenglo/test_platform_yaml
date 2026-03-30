"""
YAML 测试用例加载器
负责解析 YAML 文件并转换为 pytest 测试用例
"""
import os
import re
from typing import Any, Dict, List, Optional
import yaml


def load_yaml_cases(file_path: str) -> List[Dict[str, Any]]:
    """加载 YAML 测试用例文件"""
    with open(file_path, 'r', encoding='utf-8') as f:
        cases = yaml.safe_load(f)
    if not cases:
        return []
    # 确保返回的是列表
    if isinstance(cases, dict):
        cases = [cases]
    return cases


def load_all_yaml_cases(test_dir: str = "testcases") -> List[Dict[str, Any]]:
    """加载目录下所有 YAML 测试用例"""
    all_cases = []
    for root, dirs, files in os.walk(test_dir):
        for file in files:
            if file.endswith(('.yaml', '.yml')):
                file_path = os.path.join(root, file)
                cases = load_yaml_cases(file_path)
                # 为每个用例添加来源文件信息
                for case in cases:
                    case['_source_file'] = file_path
                all_cases.extend(cases)
    return all_cases


def substitute_variables(text: str, context: Dict[str, Any] = None) -> str:
    """替换变量占位符
    支持的变量格式: ${var_name}
    """
    if not isinstance(text, str):
        return text

    if context is None:
        from framework.variables import global_vars
        context = global_vars.all()

    pattern = r'\$\{([^}]+)\}'

    def replace_func(match):
        var_name = match.group(1)
        if var_name in context:
            return str(context[var_name])
        # 尝试从全局变量获取
        from framework.variables import get_var
        global_val = get_var(var_name)
        if global_val is not None:
            return str(global_val)
        # 保留原样
        return match.group(0)

    return re.sub(pattern, replace_func, text)


def resolve_variable(value: Any, context: Dict[str, Any] = None) -> Any:
    """解析变量，支持递归解析"""
    if isinstance(value, str):
        # 循环解析直到没有变量为止
        old_value = None
        while old_value != value:
            old_value = value
            value = substitute_variables(value, context)
        return value
    elif isinstance(value, dict):
        return {k: resolve_variable(v, context) for k, v in value.items()}
    elif isinstance(value, list):
        return [resolve_variable(item, context) for item in value]
    return value