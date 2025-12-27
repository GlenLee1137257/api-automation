# coding = utf-8
"""
测试基类 - 提供通用的测试方法和断言
"""

import pytest
from util.logger_util import get_logger
from util.request_util import RequestUtil
from util.db_util import MysqlDb
from config.config import Config

logger = get_logger()


class BaseTest:
    """
    测试基类
    
    提供通用的测试方法：
    1. HTTP请求封装
    2. 通用断言方法
    3. 数据库操作方法
    4. 测试数据准备和清理方法
    """
    
    def setup_method(self):
        """每个测试方法执行前的setup"""
        self.request_util = RequestUtil()
        self.logger = logger  # 初始化logger，供子类使用
        logger.info(f"开始执行测试方法: {self.__class__.__name__}")
    
    def teardown_method(self):
        """每个测试方法执行后的teardown"""
        logger.info(f"结束执行测试方法: {self.__class__.__name__}")
    
    # ==================== HTTP请求方法 ====================
    
    def get(self, url, params=None, headers=None):
        """GET请求封装"""
        return self.request_util.request(url, 'get', headers=headers, param=params)
    
    def post(self, url, data=None, headers=None):
        """POST请求封装"""
        return self.request_util.request(url, 'post', headers=headers, param=data)
    
    def put(self, url, data=None, headers=None):
        """PUT请求封装"""
        return self.request_util.request(url, 'put', headers=headers, param=data)
    
    def delete(self, url, params=None, headers=None):
        """DELETE请求封装"""
        return self.request_util.request(url, 'delete', headers=headers, param=params)
    
    # ==================== 通用断言方法 ====================
    
    def assert_success(self, response, success_code=0, msg=""):
        """
        断言接口调用成功
        
        支持两种响应格式：
        1. {code, message, data} - 标准格式
        2. {errno, errmsg, data} - 自定义格式
        
        :param response: 接口响应
        :param success_code: 成功的业务状态码（默认0，支持字符串"0"或数字0）
        :param msg: 自定义断言消息
        """
        assert response is not None, f"{msg} - 响应为空"
        
        # 支持两种响应格式：errno/errmsg 或 code/message
        if "errno" in response:
            # 自定义格式：{errno, errmsg, data}
            actual_code = response.get("errno")
            error_msg = response.get("errmsg", "")
            # 统一转换为字符串比较（因为errno可能是字符串"0"）
            success_code_str = str(success_code)
            assert str(actual_code) == success_code_str, \
                f"{msg} - 业务状态码错误，期望: {success_code_str}, 实际: {actual_code}, 消息: {error_msg}"
        else:
            # 标准格式：{code, message, data}
            actual_code = response.get("code")
            error_msg = response.get("message", "")
            assert actual_code == success_code, \
                f"{msg} - 业务状态码错误，期望: {success_code}, 实际: {actual_code}, 消息: {error_msg}"
        
        logger.info(f"✅ 断言成功: {msg or '接口调用成功'}")
    
    def assert_fail(self, response, fail_code, msg=""):
        """
        断言接口调用失败（用于测试异常场景）
        
        :param response: 接口响应
        :param fail_code: 失败的业务状态码
        :param msg: 自定义断言消息
        """
        assert response is not None, f"{msg} - 响应为空"
        assert response.get("code") == fail_code, \
            f"{msg} - 业务状态码错误，期望: {fail_code}, 实际: {response.get('code')}"
        logger.info(f"✅ 断言成功: {msg or '接口正确返回失败状态'}")
    
    def assert_has_key(self, response, key, msg=""):
        """
        断言响应数据中包含指定key
        
        :param response: 接口响应
        :param key: 期望的key（支持嵌套，如 "data.list"）
        :param msg: 自定义断言消息
        """
        keys = key.split(".")
        current = response
        for k in keys:
            assert k in current, f"{msg} - 响应数据中缺少字段: {k}"
            current = current[k]
        logger.info(f"✅ 断言成功: {msg or f'响应包含字段 {key}'}")
    
    def assert_list_not_empty(self, response, data_key="data", msg=""):
        """
        断言响应数据列表不为空
        
        :param response: 接口响应
        :param data_key: 数据列表的key（默认"data"）
        :param msg: 自定义断言消息
        """
        data = response.get(data_key)
        assert data is not None, f"{msg} - 数据列表为None"
        assert isinstance(data, list), f"{msg} - 数据不是列表类型"
        assert len(data) > 0, f"{msg} - 数据列表为空"
        logger.info(f"✅ 断言成功: {msg or '数据列表不为空'}, 列表长度: {len(data)}")
    
    def assert_equal(self, actual, expected, msg=""):
        """
        断言两个值相等
        
        :param actual: 实际值
        :param expected: 期望值
        :param msg: 自定义断言消息
        """
        assert actual == expected, f"{msg} - 值不相等，期望: {expected}, 实际: {actual}"
        logger.info(f"✅ 断言成功: {msg or '值相等'}")
    
    def assert_contains(self, text, substring, msg=""):
        """
        断言文本包含子字符串
        
        :param text: 文本
        :param substring: 子字符串
        :param msg: 自定义断言消息
        """
        assert substring in str(text), f"{msg} - 文本不包含: {substring}"
        logger.info(f"✅ 断言成功: {msg or f'文本包含 {substring}'}")
    
    # ==================== 数据库操作方法 ====================
    
    def query_db(self, sql, state="all"):
        """
        查询数据库
        
        :param sql: SQL语句
        :param state: all-查询所有, one-查询单条
        :return: 查询结果
        """
        db = MysqlDb()
        result = db.query(sql, state=state)
        logger.info(f"数据库查询: {sql}")
        return result
    
    def execute_db(self, sql):
        """
        执行数据库操作（INSERT/UPDATE/DELETE）
        
        :param sql: SQL语句
        :return: 影响行数
        """
        db = MysqlDb()
        rows = db.execute(sql)
        logger.info(f"数据库执行: {sql}, 影响行数: {rows}")
        return rows
    
    def assert_db_record_exists(self, table, condition, msg=""):
        """
        断言数据库中存在指定记录
        
        :param table: 表名
        :param condition: WHERE条件（如 "id=1"）
        :param msg: 自定义断言消息
        """
        sql = f"SELECT COUNT(*) as count FROM `{table}` WHERE {condition}"
        result = self.query_db(sql, state="one")
        count = result.get("count", 0)
        assert count > 0, f"{msg} - 数据库中不存在记录: {condition}"
        logger.info(f"✅ 断言成功: {msg or '数据库记录存在'}")
    
    # ==================== 测试数据准备和清理方法 ====================
    
    def prepare_test_data(self):
        """
        准备测试数据（子类可以重写此方法）
        
        示例：
        def prepare_test_data(self):
            self.test_user_id = self.create_test_user()
            self.test_course_id = self.create_test_course()
        """
        pass
    
    def cleanup_test_data(self):
        """
        清理测试数据（子类可以重写此方法）
        
        示例：
        def cleanup_test_data(self):
            self.delete_test_user(self.test_user_id)
            self.delete_test_course(self.test_course_id)
        """
        pass

