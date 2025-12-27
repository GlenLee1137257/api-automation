# coding = utf-8
"""
配置文件管理
支持多环境配置（test/staging/prod）
"""

import os


class Config:
    """基础配置类"""
    
    # 项目根目录
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # 测试报告目录
    REPORT_DIR = os.path.join(BASE_DIR, "report", "html")
    
    # 测试数据目录
    DATA_DIR = os.path.join(BASE_DIR, "data")
    
    # 日志目录
    LOG_DIR = os.path.join(BASE_DIR, "logs")
    
    # 当前环境（test/staging/prod）
    ENV = os.getenv("ENV", "test").lower()
    
    # 数据库配置
    # 使用方式：根据实际项目配置数据库信息
    DB_CONFIG = {
        "test": {
            "host": "127.0.0.1",
            "port": 3306,
            "user": "root",
            "password": "your_password_here",  # 请替换为实际密码
            "database": "test_db",
            "charset": "utf8mb4"
        },
        "staging": {
            "host": "127.0.0.1",
            "port": 3306,
            "user": "root",
            "password": "your_password_here",  # 请替换为实际密码
            "database": "staging_db",
            "charset": "utf8mb4"
        },
        "prod": {
            "host": "127.0.0.1",
            "port": 3306,
            "user": "root",
            "password": "your_password_here",  # 请替换为实际密码
            "database": "prod_db",
            "charset": "utf8mb4"
        }
    }
    
    # 接口域名配置
    # 使用方式：根据实际项目配置API域名
    API_HOST = {
        "test": "https://api-test.example.com",
        "staging": "https://api-staging.example.com",
        "prod": "https://api.example.com"
    }
    
    # API路径前缀（根据实际接口路径添加）
    API_PREFIX = "/api/v1"  # API路径前缀
    
    # 请求超时时间（秒）
    REQUEST_TIMEOUT = 30
    
    # 请求重试配置
    RETRY_CONFIG = {
        "max_retries": 3,      # 最大重试次数
        "retry_delay": 1       # 重试间隔（秒）
    }
    
    # Token/Cookie配置
    TOKEN_CONFIG = {
        "type": "Bearer",      # Bearer / Cookie
        "header_name": "Authorization",  # 请求头名称
        "token_prefix": "Bearer ",  # Token前缀（Cookie类型可为空字符串）
        "expire_time": 86400,   # Token过期时间（秒），默认24小时
        "refresh_before": 3600  # 过期前多少秒刷新Token（提前1小时）
    }
    
    # 测试环境Token/Cookie
    # 使用方式：从浏览器或接口获取后填写
    TEST_TOKEN = {
        "test": "your_test_token_here",  # 测试环境Token（请替换）
        "staging": "your_staging_token_here",  # 预发环境Token（请替换）
        "prod": ""   # 生产环境Token（通常不在代码中配置）
    }
    
    # 邮件配置（可选，用于测试报告发送）
    MAIL_CONFIG = {
        "test": {
            "host": "smtp.example.com",
            "port": 465,
            "sender": "test@example.com",
            "auth_code": "your_auth_code_here",  # SMTP授权码
            "receivers": ["receiver@example.com"]
        },
        "staging": {
            "host": "smtp.example.com",
            "port": 465,
            "sender": "test@example.com",
            "auth_code": "your_auth_code_here",
            "receivers": ["receiver@example.com"]
        },
        "prod": {
            "host": "smtp.example.com",
            "port": 465,
            "sender": "test@example.com",
            "auth_code": "your_auth_code_here",
            "receivers": ["receiver@example.com"]
        }
    }
    
    # 测试账号配置
    TEST_ACCOUNT = {
        "username": "test_user",        # 请填写测试账号用户名
        "password": "test_password",    # 请填写测试账号密码
        "phone": "13800138000",         # 请填写测试账号手机号（如果需要）
        "email": "test@example.com"     # 请填写测试账号邮箱（如果需要）
    }
    
    @classmethod
    def get_db_config(cls):
        """获取当前环境的数据库配置"""
        return cls.DB_CONFIG.get(cls.ENV, cls.DB_CONFIG["test"])
    
    @classmethod
    def get_api_host(cls):
        """
        获取当前环境的接口域名
        
        Returns:
            str: 接口域名
        """
        return cls.API_HOST.get(cls.ENV, cls.API_HOST["test"])
    
    @classmethod
    def get_token(cls):
        """
        获取当前环境的Token
        
        Returns:
            str: Token
        """
        return cls.TEST_TOKEN.get(cls.ENV, cls.TEST_TOKEN["test"])
    
    @classmethod
    def get_mail_config(cls):
        """获取当前环境的邮件配置"""
        return cls.MAIL_CONFIG.get(cls.ENV, cls.MAIL_CONFIG["test"])


# 创建必要的目录
for dir_path in [Config.REPORT_DIR, Config.DATA_DIR, Config.LOG_DIR]:
    os.makedirs(dir_path, exist_ok=True)

