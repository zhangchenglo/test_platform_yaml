# API 接口自动化测试框架

一个专为小白设计的接口自动化测试框架，通过 YAML 文件编写测试用例，无需编写代码即可完成接口测试。

## 特性

- 📝 YAML 编写测试用例 - 无需编程基础
- 🔄 支持变量传递 - Cookie、Session、Token 自动保存和使用
- 📊 Allure 报告 -  beautiful 的测试报告
- ✅ pytest + requests - 成熟稳定的技术栈

## 目录结构

```
test_platform_ymal/
├── framework/              # 框架核心代码（无需修改）
│   ├── __init__.py
│   ├── loader.py           # YAML 加载器
│   ├── http_client.py     # HTTP 请求处理
│   ├── assertion.py      # 断言处理
│   └── variables.py     # 变量管理
├── testcases/            # 测试用例目录（在这里写用例）
│   └── demo.yaml       # 示例
├── test_api.py          # pytest 入口（无需修改）
├── conftest.py         # pytest 配置
├── pytest.ini         # pytest 配置
├── run_tests.sh        # 运行脚本
└── reports/           # 测试报告
```

## 快速开始

### 1. 安装依赖

```bash
# 创建虚拟环境（可选）
python3 -m venv .venv

# 激活虚拟环境
source .venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 编写测试用例

在 `testcases/` 目录下创建 `.yaml` 文件，示例：

```yaml
-
  name: 测试获取用户信息
  request:
    method: GET
    url: https://httpbin.org/get
    headers:
      User-Agent: my-app
  assert:
    - type: status_code
      expected: 200
      actual: "${status_code}"
```

### 3. 运行测试

```bash
# 方式1：使用脚本
./run_tests.sh

# 方式2：手动运行
pytest test_api.py -v --alluredir=reports/allure-results
allure generate reports/allure-results -o reports/allure-report --clean

# 查看报告
open reports/allure-report/index.html
```

---

## YAML 用例写法详解

### 基础结构

每个测试用例包含以下部分：

```yaml
-
  name: 用例名称（必填）
  description: 用例描述（可选）
  request:           # 请求配置（必填）
    method: GET      # 请求方法
    url: URL地址    # 请求地址
    headers: {}     # 请求头
    params: {}      # URL 参数
    json: {}        # JSON 请求体
    data: {}        # 表单数据
  save: []           # 保存变量（可选）
  assert: []         # 断言列表（必填）
```

### 1. 基础 GET 请求

```yaml
-
  name: 获取用户列表
  request:
    method: GET
    url: https://httpbin.org/get
    headers:
      Accept: application/json
  assert:
    - type: status_code
      expected: 200
```

### 2. POST JSON 请求

```yaml
-
  name: 用户登录
  request:
    method: POST
    url: https://httpbin.org/post
    headers:
      Content-Type: application/json
    json:
      username: admin
      password: 123456
  assert:
    - type: status_code
      expected: 200
    - type: contains
      expected: admin
      actual: "${response_text}"
```

### 3. POST Form 表单请求

```yaml
-
  name: 提交表单
  request:
    method: POST
    url: https://httpbin.org/post
    data:
      username: testuser
      email: test@example.com
  assert:
    - type: status_code
      expected: 200
```

---

## 断言说明

### 支持的断言类型

| type | 说明 | 示例 |
|------|------|------|
| `status_code` | 状态码 | `expected: 200` |
| `equals` | 完全相等 | `expected: value` |
| `contains` | 包含判断 | `expected: "成功"` |
| `jsonpath` | JSON提取 | `actual: "$.data.name"` |
| `regex` | 正则匹配 | `expected: "^\\d+$"` |

### 1. 状态码断言

```yaml
assert:
  - type: status_code
    expected: 200
    actual: "${status_code}"
```

### 2. 包含断言

```yaml
assert:
  - type: contains
    expected: success
    actual: "${response_text}"
    message: "响应应该包含 success"
```

### 3. JSONPath 断言

从 JSON 响应中提取数据并断言：

```yaml
assert:
  - type: jsonpath
    expected: 张三
    actual: "$.data.name"
    message: "用户名应该是张三"
```

支持的特殊变量：
- `${status_code}` - 响应状态码
- `${response_text}` - 响应文本
- `${response_json}` - 响应 JSON
- `${response_headers}` - 响应头

---

## 变量传递（重点）

框架支持在用例之间传递数据，如 Cookie、Token、Session 等。

### 1. 保存变量

在登录接口后保存 Token 或 Cookie：

```yaml
-
  name: 用户登录
  request:
    method: POST
    url: https://httpbin.org/post
    json:
      username: admin
      password: 123456
  # 保存响应数据到变量
  save:
    - key: auth_token
      from: json
      path: "$.json.username"
    - key: user_cookies
      from: cookies
      path: "session"
  assert:
    - type: status_code
      expected: 200
```

### 2. 使用变量

在后续请求中引用保存的变量：

```yaml
-
  name: 获取用户信息
  request:
    method: GET
    url: https://httpbin.org/headers
    # 使用保存的变量，用 ${变量名} 格式
    headers:
      Authorization: "Bearer ${auth_token}"
      X-Session: "${user_cookies}"
  assert:
    - type: status_code
      expected: 200
```

### save 配置说明

| from | 说明 | path 示例 |
|------|------|----------|
| `json` | JSON 响应体 | `$.data.token` 或 `token` |
| `headers` | 响应头 | `Authorization` |
| `cookies` | Cookie | `session_id` |
| `status_code` | 状态码 | 直接获取 |
| `text` | 响应文本 | 直接获取 |

### 完整示例：登录 + 查询用户

```yaml
# testcases/user_test.yaml

-
  name: 用户登录
  request:
    method: POST
    url: https://httpbin.org/post
    json:
      username: testuser
      password: password123
  save:
    - key: login_token
      from: json
      path: "$.json.username"
  assert:
    - type: status_code
      expected: 200

-
  name: 获取用户列表
  request:
    method: GET
    url: https://httpbin.org/get
    headers:
      Authorization: "Bearer ${login_token}"
  assert:
    - type: status_code
      expected: 200
    - type: jsonpath
      expected: httpbin
      actual: "$.origin"
```

---

## 运行和报告

### 运行测试

```bash
# 运行所有测试
pytest test_api.py -v

# 运行单个 YAML 文件（调试用）
YAML_FILE=testcases/demo.yaml pytest test_api.py -v

# 或使用完整路径
YAML_FILE=/Users/zhangchenglong/DEV/temp/test_platform_ymal/testcases/demo.yaml pytest test_api.py -v

# 运行指定用例（用例名包含关键字）
pytest test_api.py -v -k "登录"

# 生成 Allure 报告
pytest test_api.py -v --alluredir=reports/allure-results
allure generate reports/allure-results -o reports/allure-report --clean
open reports/allure-report/index.html
```

### 使用运行脚本

```bash
./run_tests.sh
```

脚本会自动：
1. 激活虚拟环境
2. 安装依赖
3. 运行测试
4. 生成 Allure 报告
5. 打开报告

---

## 常见问题

### Q: 如何只运行某个文件？

```bash
pytest test_api.py -v --co  # 查看收集的用例
pytest test_api.py::test_api -v -k "登录"  # 运行包含"登录"的用例
```

### Q: 断言失败怎么办？

检查：
1. 状态码是否正确
2. JSONPath 路径是否正确（格式：`$.data.name`）
3. 响应内容是否符合预期

### Q: 变量获取失败？

1. 检查 `save` 配置是否正确
2. 检查 `from` 来源是否正确（json/headers/cookies）
3. 检查 JSONPath 路径是否存在

### Q: 如���调试？

可以在 YAML 中添加打印：

```yaml
-
  name: 调试用例
  request:
    method: GET
    url: https://httpbin.org/get
  assert:
    - type: status_code
      expected: 200
```

然后运行查看详细输出。

---

## 联系支持

如果有问题，请检查：
1. 依赖是否正确安装
2. YAML 格式是否正确（缩进很重要）
3. URL 是否可访问

祝测试愉快！