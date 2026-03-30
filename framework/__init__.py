"""
测试框架初始化
"""
from framework.http_client import HttpClient
from framework.loader import load_yaml_cases, load_all_yaml_cases
from framework.assertion import AssertionHandler, AssertError
from framework.variables import (
    global_vars,
    set_var,
    get_var,
    clear_vars,
    save_response_to_vars
)

__all__ = [
    'HttpClient',
    'load_yaml_cases',
    'load_all_yaml_cases',
    'AssertionHandler',
    'AssertError',
    'global_vars',
    'set_var',
    'get_var',
    'clear_vars',
    'save_response_to_vars'
]