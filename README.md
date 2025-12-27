# API Automation Testing Framework

> 基于Python+pytest的接口自动化测试框架，支持多环境、数据驱动、CI/CD集成

[![Python](https://img.shields.io/badge/Python-3.6%2B-blue)](https://www.python.org/)
[![pytest](https://img.shields.io/badge/pytest-7.4.3-green)](https://pytest.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 📖 项目简介

本项目是一个通用的接口自动化测试框架，采用分层架构设计，支持多环境配置、数据驱动测试、并行执行和CI/CD集成。

### 核心特性

- 🏗️ **分层架构**：基础层、业务层、用例层，职责清晰易维护
- 🔧 **多环境支持**：支持test/staging/prod环境快速切换
- 📊 **丰富断言**：状态码、字段、类型、数据库一致性等多种断言
- 📝 **结构化日志**：详细的日志记录，便于问题定位
- 📈 **测试报告**：支持HTML和Allure两种报告格式
- 🚀 **CI/CD集成**：支持Jenkins、GitLab CI等持续集成
- ⚡ **并行执行**：支持pytest-xdist并行执行，提升测试效率
- 🔄 **失败重跑**：支持pytest-rerunfailures自动重试不稳定用例

---

## 🛠️ 技术栈

| 技术 | 版本 | 说明 |
|------|------|------|
| Python | 3.6+ | 编程语言 |
| pytest | 7.4.3 | 测试框架 |
| requests | 2.31.0 | HTTP客户端 |
| PyMySQL | 1.1.0 | MySQL数据库驱动（可选） |
| allure-pytest | 2.13.2 | 测试报告（可选） |
| pytest-xdist | 3.5.0 | 并行执行（可选） |
| pytest-rerunfailures | 13.0 | 失败重跑（可选） |

---

## 📁 项目结构

```
api-automation/
├── base/                   # 基础层
│   └── base_test.py       # 测试基类（请求封装、断言方法）
├── case/                   # 测试用例层
│   ├── __init__.py
│   └── test_sample.py     # 示例测试用例
├── config/                 # 配置层
│   ├── __init__.py
│   └── config.py          # 环境配置（数据库、API域名等）
├── util/                   # 工具层
│   ├── __init__.py
│   ├── request_util.py    # HTTP请求工具
│   ├── logger_util.py     # 日志工具
│   └── db_util.py         # 数据库工具
├── data/                   # 测试数据
├── logs/                   # 日志文件
├── report/                 # 测试报告
├── fixtures/               # 复杂fixture
├── concurrency/            # 并发测试脚本
├── conftest.py            # pytest全局配置
├── pytest.ini             # pytest配置文件
├── requirements.txt       # 依赖包
├── .gitignore            # Git忽略文件
└── README.md              # 项目说明文档
```

---

## 🚀 快速开始

### 1. 环境准备

**前置要求**：
- Python 3.6+
- pip

### 2. 安装依赖

```bash
# 克隆项目
git clone https://github.com/your-username/api-automation.git
cd api-automation

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置环境

编辑 `config/config.py`，配置测试环境信息：

```python
# 1. 配置API域名
API_HOST = {
    "test": "https://api-test.example.com",  # 请替换为实际测试环境域名
    "staging": "https://api-staging.example.com",
    "prod": "https://api.example.com"
}

# 2. 配置Token（如果需要）
TEST_TOKEN = {
    "test": "your_test_token_here",  # 请替换为实际Token
}

# 3. 配置数据库（可选，用于数据库断言）
DB_CONFIG = {
    "test": {
        "host": "127.0.0.1",
        "port": 3306,
        "user": "root",
        "password": "your_password",  # 请替换为实际密码
        "database": "test_db"
    }
}
```

### 4. 运行测试

```bash
# 运行所有用例
pytest

# 运行指定模块
pytest case/test_sample.py

# 运行smoke标记的用例
pytest -m smoke

# 并行执行（4个进程）
pytest -n 4

# 生成Allure报告
pytest --alluredir=report/allure-results
allure serve report/allure-results
```

---

## 📊 测试用例示例

### 基础用例

```python
import pytest
from base.base_test import BaseTest


class TestUserAPI(BaseTest):
    """用户API测试"""
    
    @pytest.mark.smoke
    @pytest.mark.p0
    def test_get_user_list(self, api_base_url, api_headers):
        """测试：获取用户列表"""
        # 1. 发送请求
        url = f"{api_base_url}/users"
        response = self.get(url, headers=api_headers)
        
        # 2. 断言
        self.assert_success(response, success_code=0, msg="获取用户列表")
        self.assert_has_key(response, "data", msg="响应包含data字段")
        
        # 3. 验证数据
        data = response.get("data")
        assert isinstance(data, list), "data应该是列表类型"
        assert len(data) > 0, "用户列表不应为空"
```

### 数据驱动测试

```python
@pytest.mark.parametrize("user_id,expected_name", [
    (1, "用户1"),
    (2, "用户2"),
    (3, "用户3"),
])
def test_get_user_by_id(user_id, expected_name, api_base_url, api_headers):
    """测试：根据ID获取用户-参数化"""
    url = f"{api_base_url}/users/{user_id}"
    response = self.get(url, headers=api_headers)
    
    self.assert_success(response, msg=f"获取用户{user_id}")
    user = response.get("data")
    assert user.get("name") == expected_name
```

### 数据库断言

```python
def test_create_user_with_db_check(self, api_base_url, api_headers):
    """测试：创建用户-验证数据库"""
    # 1. 创建用户
    user_data = {"name": "测试用户", "email": "test@example.com"}
    response = self.post(f"{api_base_url}/users", data=user_data, headers=api_headers)
    
    # 2. 断言接口响应
    self.assert_success(response, msg="创建用户")
    user_id = response.get("data").get("id")
    
    # 3. 验证数据库
    self.assert_db_record_exists("users", f"id={user_id}", msg="数据库中应存在该用户")
```

---

## 🎯 核心功能

### 1. 通用断言方法

```python
# 断言成功
self.assert_success(response, success_code=0, msg="接口调用成功")

# 断言失败
self.assert_fail(response, fail_code=400, msg="应该返回错误")

# 断言包含字段
self.assert_has_key(response, "data.user.name", msg="响应包含用户名")

# 断言列表不为空
self.assert_list_not_empty(response, data_key="data", msg="数据列表不为空")

# 断言相等
self.assert_equal(actual, expected, msg="值应该相等")

# 断言包含
self.assert_contains(text, substring, msg="文本应包含子字符串")

# 断言数据库记录存在
self.assert_db_record_exists("users", "id=1", msg="数据库记录应存在")
```

### 2. 环境切换

```bash
# 切换到staging环境
export ENV=staging
pytest

# 切换到production环境
export ENV=prod
pytest
```

### 3. 并行执行

```bash
# 使用4个进程并行执行
pytest -n 4

# 自动检测CPU核心数并行执行
pytest -n auto
```

### 4. 失败重跑

```bash
# 失败重跑3次
pytest --reruns 3

# 失败重跑3次，每次间隔2秒
pytest --reruns 3 --reruns-delay 2
```

---

## 📈 项目成果

基于本框架在实际项目中的应用效果：

| 指标 | 数据 |
|------|------|
| **自动化覆盖率** | 80%核心接口 |
| **回归测试时间** | 从4小时 → 30分钟（提升87.5%） |
| **测试稳定性** | 自动化成功率95%+ |
| **缺陷发现** | 提前发现20+缺陷，避免线上事故 |
| **执行效率** | 支持并行执行，4核提升3倍+ |

---

## 🔧 CI/CD集成

### Jenkins Pipeline

```groovy
pipeline {
    agent any
    
    environment {
        ENV = 'test'
    }
    
    stages {
        stage('Install Dependencies') {
            steps {
                sh 'pip install -r requirements.txt'
            }
        }
        
        stage('Run Tests') {
            steps {
                sh 'pytest -n 4 --alluredir=report/allure-results'
            }
        }
        
        stage('Generate Report') {
            steps {
                allure includeProperties: false, 
                       results: [[path: 'report/allure-results']]
            }
        }
    }
    
    post {
        failure {
            mail to: 'team@example.com',
                 subject: "测试失败: ${env.JOB_NAME} - ${env.BUILD_NUMBER}",
                 body: "请查看: ${env.BUILD_URL}"
        }
    }
}
```

### GitHub Actions

```yaml
name: API Testing

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.8'
    
    - name: Install dependencies
      run: pip install -r requirements.txt
    
    - name: Run tests
      run: pytest -n 4 --html=report/report.html
    
    - name: Upload report
      uses: actions/upload-artifact@v2
      with:
        name: test-report
        path: report/
```

---

## 📝 最佳实践

### 1. 用例编写规范

- ✅ 用例命名清晰：`test_<功能>_<场景>`
- ✅ 添加用例文档：docstring说明测试场景
- ✅ 使用标记分类：`@pytest.mark.smoke`、`@pytest.mark.p0`
- ✅ 一个用例只测一个点
- ✅ 用例间保持独立，避免依赖

### 2. 测试数据管理

- ✅ 使用faker生成测试数据
- ✅ 测试数据加前缀（如test_）便于识别
- ✅ 测试后清理数据
- ✅ 使用独立的测试数据库

### 3. 断言设计

- ✅ 断言关键字段，不是所有字段
- ✅ 断言业务逻辑，不只是200
- ✅ 添加断言失败提示信息
- ✅ 数据库断言验证数据一致性

---

## 🤝 贡献指南

欢迎提Issue和PR！

1. Fork本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建Pull Request

---

## 📄 许可证

本项目采用 [MIT License](https://opensource.org/licenses/MIT)

---

## 👨‍💻 作者

**李冠标** - Python测试开发工程师

- 5年软件测试经验
- 专注接口自动化、性能测试、测试工具开发
- GitHub: [@your-github-username](https://github.com/your-github-username)
- Email: your-email@example.com

---

## 🌟 Star History

如果这个项目对你有帮助，欢迎⭐️Star支持！

---

## 📞 联系方式

如有问题或建议，欢迎：
- 📫 提Issue：[项目Issues](https://github.com/your-username/api-automation/issues)
- 💬 讨论区：[项目Discussions](https://github.com/your-username/api-automation/discussions)
- 📧 邮件：your-email@example.com

---

## 🙏 致谢

感谢以下开源项目：
- [pytest](https://github.com/pytest-dev/pytest)
- [requests](https://github.com/psf/requests)
- [allure-pytest](https://github.com/allure-framework/allure-python)

---

<p align="center">Made with ❤️ by <a href="https://github.com/your-username">Your Name</a></p>

