# 快速入门指南

> 5分钟快速上手API自动化测试框架

---

## 第一步：安装依赖（1分钟）

```bash
cd api-automation
pip install -r requirements.txt
```

---

## 第二步：配置环境（2分钟）

编辑 `config/config.py`：

```python
# 1. 配置API域名（必填）
API_HOST = {
    "test": "https://your-api-test.example.com",  # 改为你的测试环境域名
}

# 2. 配置Token（如果需要鉴权）
TEST_TOKEN = {
    "test": "your_token_here",  # 从浏览器或登录接口获取
}

# 3. 配置数据库（可选，用于数据库断言）
DB_CONFIG = {
    "test": {
        "host": "127.0.0.1",
        "user": "root",
        "password": "your_password",  # 改为实际密码
        "database": "test_db"
    }
}
```

---

## 第三步：编写测试用例（1分钟）

编辑 `case/test_sample.py` 或创建新文件：

```python
import pytest
from base.base_test import BaseTest


class TestMyAPI(BaseTest):
    """我的API测试"""
    
    @pytest.mark.smoke
    def test_get_users(self, api_base_url, api_headers):
        """测试：获取用户列表"""
        # 1. 发送请求
        url = f"{api_base_url}/users"
        response = self.get(url, headers=api_headers)
        
        # 2. 断言
        self.assert_success(response, msg="获取用户列表")
        self.assert_has_key(response, "data")
        
        # 3. 验证数据
        data = response.get("data")
        assert len(data) > 0, "用户列表不应为空"
```

---

## 第四步：运行测试（1分钟）

```bash
# 运行所有用例
pytest

# 运行smoke标记的用例
pytest -m smoke

# 生成HTML报告
pytest --html=report/report.html

# 并行执行
pytest -n 4
```

---

## 常见问题

### Q1: 如何切换环境？

```bash
# 切换到staging环境
export ENV=staging
pytest

# 或在Windows PowerShell中
$env:ENV="staging"
pytest
```

### Q2: 如何查看日志？

日志文件位置：`logs/pytest.log`

### Q3: 如何处理Token过期？

1. 重新获取Token
2. 更新 `config/config.py` 中的 `TEST_TOKEN`
3. 重新运行测试

### Q4: 如何添加新的测试用例？

1. 在 `case/` 目录下创建新文件（如 `test_order.py`）
2. 继承 `BaseTest` 类
3. 编写测试方法（方法名以 `test_` 开头）
4. 运行 `pytest case/test_order.py`

---

## 下一步

- 📖 查看 [README.md](README.md) 了解更多功能
- 💡 查看 [case/test_sample.py](case/test_sample.py) 学习更多示例
- 🔧 根据实际项目调整 `config/config.py` 配置

---

祝测试愉快！🚀

