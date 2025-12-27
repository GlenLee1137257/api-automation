# Concurrency 目录说明

本目录用于存放并发测试和性能测试脚本。

## 用途

用于存放以下类型的测试：

1. **并发测试脚本**
   - 多线程并发请求
   - 验证分布式锁
   - 测试并发冲突

2. **性能测试脚本**
   - 压力测试
   - TPS/QPS测试
   - 性能基准测试

3. **专项测试**
   - 稳定性测试
   - 长时间运行测试

## 示例

```python
# concurrency/concurrent_test.py
import threading
import requests

def concurrent_request():
    """并发请求"""
    response = requests.post("https://api.example.com/users")
    return response.status_code == 200

# 模拟100并发
threads = []
for i in range(100):
    t = threading.Thread(target=concurrent_request)
    threads.append(t)
    t.start()

for t in threads:
    t.join()
```

## 运行方式

```bash
# 直接运行Python脚本
python concurrency/concurrent_test.py
```

