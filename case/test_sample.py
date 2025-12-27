# coding = utf-8
"""
示例测试用例

这是一个示例测试文件，演示如何编写接口自动化测试用例
"""

import pytest
from base.base_test import BaseTest


class TestSampleAPI(BaseTest):
    """示例API测试类"""
    
    @pytest.mark.smoke
    @pytest.mark.p0
    def test_get_user_list_success(self, api_base_url, api_headers):
        """
        测试：获取用户列表-正向用例
        
        场景：
        1. 发送GET请求获取用户列表
        2. 验证返回状态码200
        3. 验证返回数据格式正确
        4. 验证列表不为空
        """
        # 1. 发送请求
        url = f"{api_base_url}/users"
        response = self.get(url, headers=api_headers)
        
        # 2. 断言状态码
        self.assert_success(response, success_code=0, msg="获取用户列表")
        
        # 3. 断言响应包含data字段
        self.assert_has_key(response, "data", msg="响应包含data字段")
        
        # 4. 断言data是列表且不为空
        data = response.get("data")
        assert isinstance(data, list), "data应该是列表类型"
        assert len(data) > 0, "用户列表不应为空"
        
        # 5. 断言列表中第一个用户包含必要字段
        if data:
            user = data[0]
            assert "id" in user, "用户数据应包含id字段"
            assert "name" in user, "用户数据应包含name字段"
            assert "email" in user, "用户数据应包含email字段"
    
    @pytest.mark.regression
    @pytest.mark.p0
    def test_get_user_by_id_success(self, api_base_url, api_headers):
        """
        测试：根据ID获取用户信息-正向用例
        
        场景：
        1. 发送GET请求获取指定ID的用户信息
        2. 验证返回状态码200
        3. 验证返回的用户ID正确
        """
        # 1. 发送请求
        user_id = 1
        url = f"{api_base_url}/users/{user_id}"
        response = self.get(url, headers=api_headers)
        
        # 2. 断言
        self.assert_success(response, success_code=0, msg="获取用户信息")
        self.assert_has_key(response, "data", msg="响应包含data字段")
        
        # 3. 验证用户ID
        user = response.get("data")
        self.assert_equal(user.get("id"), user_id, msg="用户ID应该匹配")
    
    @pytest.mark.regression
    @pytest.mark.p1
    def test_get_user_by_invalid_id(self, api_base_url, api_headers):
        """
        测试：获取不存在的用户-负向用例
        
        场景：
        1. 发送GET请求获取不存在的用户ID
        2. 验证返回错误状态码
        3. 验证错误提示信息
        """
        # 1. 发送请求（使用一个不存在的ID）
        user_id = 999999
        url = f"{api_base_url}/users/{user_id}"
        response = self.get(url, headers=api_headers)
        
        # 2. 断言返回错误（状态码不为0）
        assert response.get("code") != 0, "应该返回错误状态码"
        
        # 3. 验证错误提示
        error_msg = response.get("message", "")
        self.assert_contains(error_msg, "不存在", msg="错误提示应包含'不存在'")
    
    @pytest.mark.regression
    @pytest.mark.p1
    def test_create_user_success(self, api_base_url, api_headers):
        """
        测试：创建用户-正向用例
        
        场景：
        1. 发送POST请求创建新用户
        2. 验证返回状态码200
        3. 验证返回的用户信息正确
        """
        # 1. 准备测试数据
        user_data = {
            "name": "测试用户",
            "email": "test@example.com",
            "age": 25
        }
        
        # 2. 发送请求
        url = f"{api_base_url}/users"
        response = self.post(url, data=user_data, headers=api_headers)
        
        # 3. 断言
        self.assert_success(response, success_code=0, msg="创建用户")
        self.assert_has_key(response, "data", msg="响应包含data字段")
        
        # 4. 验证返回的用户信息
        created_user = response.get("data")
        self.assert_equal(created_user.get("name"), user_data["name"], msg="用户名应该匹配")
        self.assert_equal(created_user.get("email"), user_data["email"], msg="邮箱应该匹配")
        
        # 5. 清理测试数据（如果需要）
        # self.cleanup_test_data()
    
    @pytest.mark.regression
    @pytest.mark.p2
    def test_create_user_missing_required_field(self, api_base_url, api_headers):
        """
        测试：创建用户缺少必填字段-负向用例
        
        场景：
        1. 发送POST请求创建用户，但缺少必填字段
        2. 验证返回错误状态码
        3. 验证错误提示信息
        """
        # 1. 准备测试数据（缺少必填字段email）
        user_data = {
            "name": "测试用户"
            # 缺少email字段
        }
        
        # 2. 发送请求
        url = f"{api_base_url}/users"
        response = self.post(url, data=user_data, headers=api_headers)
        
        # 3. 断言返回错误
        assert response.get("code") != 0, "应该返回错误状态码"
        
        # 4. 验证错误提示
        error_msg = response.get("message", "")
        self.assert_contains(error_msg, "必填", msg="错误提示应包含'必填'关键字")
    
    @pytest.mark.slow
    @pytest.mark.p2
    def test_get_user_list_with_pagination(self, api_base_url, api_headers):
        """
        测试：获取用户列表-分页功能
        
        场景：
        1. 发送GET请求获取第1页用户列表
        2. 验证分页信息正确
        3. 验证返回的数据条数正确
        """
        # 1. 发送请求（第1页，每页10条）
        url = f"{api_base_url}/users"
        params = {
            "page": 1,
            "size": 10
        }
        response = self.get(url, params=params, headers=api_headers)
        
        # 2. 断言
        self.assert_success(response, success_code=0, msg="获取用户列表")
        self.assert_has_key(response, "data", msg="响应包含data字段")
        
        # 3. 验证分页信息
        data = response.get("data")
        if isinstance(data, dict):
            # 如果返回格式是 {records: [], total: 100}
            assert "records" in data, "分页数据应包含records字段"
            assert "total" in data, "分页数据应包含total字段"
            assert len(data["records"]) <= 10, "返回数据条数不应超过10条"
        else:
            # 如果返回格式是列表
            assert len(data) <= 10, "返回数据条数不应超过10条"


# ==================== 数据驱动测试示例 ====================

@pytest.mark.parametrize("user_id,expected_name", [
    (1, "用户1"),
    (2, "用户2"),
    (3, "用户3"),
])
@pytest.mark.p2
def test_get_user_by_id_parametrize(user_id, expected_name, api_base_url, api_headers):
    """
    测试：参数化测试示例
    
    使用@pytest.mark.parametrize装饰器实现数据驱动测试
    """
    # 这里只是示例，实际测试需要修改为真实的测试逻辑
    pass

