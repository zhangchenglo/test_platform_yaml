#!/bin/bash
# 运行测试并生成报告

# 激活虚拟环境
source .venv/bin/activate

# 确保依赖已安装
pip install -r requirements.txt -q

# 运行测试并生成 allure 结果
pytest test_api.py -v --alluredir=reports/allure-results

# 生成 allure 报告
allure generate reports/allure-results -o reports/allure-report --clean

# 打开报告
echo "测试完成，报告生成在 reports/allure-report 目录"
echo "可以使用以下命令打开报告:"
echo "  open reports/allure-report/index.html"
echo "或使用 allure 报告服务器:"
echo "  allure open reports/allure-report"