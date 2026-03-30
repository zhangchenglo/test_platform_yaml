"""
Pytest 测试用例生成器
自动从 YAML 文件生成 pytest 测试用例
"""
import os
import pytest
from framework.loader import load_yaml_cases, resolve_variable, substitute_variables
from framework.http_client import HttpClient
from framework.assertion import AssertionHandler, AssertError
from framework.variables import save_response_to_vars, global_vars, clear_vars


# 全局 HTTP 客户端
http_client = HttpClient()


def generate_test_cases():
    """生成所有测试用例"""
    testcases_dir = "testcases"

    # 支持通过环境变量指定单个文件
    yaml_file = os.environ.get('YAML_FILE')
    if yaml_file:
        yaml_files = [yaml_file] if os.path.exists(yaml_file) else []
    else:
        # 收集所有 YAML 文件
        yaml_files = []
        for root, dirs, files in os.walk(testcases_dir):
            for file in files:
                if file.endswith(('.yaml', '.yml')):
                    yaml_files.append(os.path.join(root, file))

    if not os.path.exists(testcases_dir):
        pytest.skip(f"Testcases directory '{testcases_dir}' not found")

    if not yaml_files:
        pytest.skip(f"No YAML testcase files found")

    # 生成所有测试用例
    generated = []
    for yaml_file in yaml_files:
        cases = load_yaml_cases(yaml_file)
        for idx, case in enumerate(cases):
            case_name = case.get('name', f'test_case_{idx}')
            # 生成唯一的测试函数名
            func_name = f"test_{case_name}"
            func_name = func_name.replace(' ', '_').replace('-', '_')
            generated.append({
                'name': case_name,
                'description': case.get('description', ''),
                'request': case.get('request', {}),
                'save': case.get('save', []),  # 保存变量配置
                'assert': case.get('assert', []),
                'func_name': func_name,
                'source_file': yaml_file,
                'case_index': idx
            })

    return generated


# 生成测试函数
TEST_CASES = generate_test_cases()


@pytest.fixture(scope="session", autouse=True)
def setup_test():
    """测试开始前清空变量"""
    clear_vars()
    yield
    # 测试结束后清空
    clear_vars()


@pytest.mark.parametrize("case", TEST_CASES, ids=lambda c: c['name'])
def test_api(case):
    """API 测试用例"""
    name = case['name']
    description = case['description']
    request_config = case['request']
    save_config = case.get('save', [])
    asserts = case['assert']

    # 1. 解析变量（替换 ${var} 格式）
    method = resolve_variable(request_config.get('method', 'GET'))
    url = resolve_variable(request_config.get('url', ''))
    headers = resolve_variable(request_config.get('headers', {}))
    params = resolve_variable(request_config.get('params', {}))
    json_data = resolve_variable(request_config.get('json', {}))
    data = resolve_variable(request_config.get('data', {}))

    # 2. 发送请求
    response = http_client.request(
        method=method,
        url=url,
        headers=headers,
        params=params,
        json=json_data,
        data=data
    )

    # 3. 保存响应数据到全局变量
    save_response_to_vars(response, save_config)

    # 4. 构建断言上下文
    context = {
        'status_code': response.get('status_code'),
        'text': response.get('text'),
        'json': response.get('json'),
        'headers': response.get('headers'),
        'cookies': response.get('cookies'),
        'elapsed': response.get('elapsed'),
        'response': response
    }

    # 5. 执行断言
    handler = AssertionHandler()
    for assert_item in asserts:
        # 解析断言中的变量
        assert_item = resolve_variable(assert_item)
        try:
            handler.execute(assert_item, context)
        except AssertError as e:
            pytest.fail(f"[{name}] Assertion failed: {str(e)}")