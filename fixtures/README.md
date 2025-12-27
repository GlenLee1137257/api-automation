# Fixtures 目录说明

本目录用于存放复杂的pytest fixtures。

## 用途

用于存放以下类型的fixture：

1. **Session级别复杂fixture**
   - 数据库连接池
   - 缓存连接
   - 全局配置加载

2. **自动登录fixture**
   - 自动获取Token
   - Cookie自动刷新
   - Session管理

3. **测试数据fixture**
   - 批量测试数据生成
   - 测试数据清理

## 示例

```python
# fixtures/auth.py
import pytest

@pytest.fixture(scope="session")
def auto_login():
    """自动登录fixture"""
    # 登录逻辑
    token = login()
    return token
```

## 使用方式

在`conftest.py`中导入即可自动使用：

```python
from fixtures.auth import auto_login
```

