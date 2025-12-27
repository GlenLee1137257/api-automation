# coding = utf-8
"""
Pytest 配置文件 - 全局 Fixtures 和钩子函数
"""

import pytest
import os
import time
from datetime import datetime
from config.config import Config
from util.logger_util import get_logger
from util.request_util import RequestUtil

logger = get_logger()


# ==================== Session级别 Fixtures ====================

@pytest.fixture(scope="session", autouse=True)
def test_env_info():
    """测试环境信息（每次测试会话开始时打印）"""
    logger.info("=" * 80)
    logger.info(f"测试环境: {Config.ENV.upper()}")
    logger.info(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"Python版本: {os.sys.version}")
    logger.info("=" * 80)
    yield
    logger.info("=" * 80)
    logger.info(f"结束时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 80)


# ==================== Function级别 Fixtures ====================

@pytest.fixture(scope="function")
def request_util():
    """HTTP请求工具（每个测试函数一个实例）"""
    return RequestUtil()


@pytest.fixture(scope="session")
def api_base_url():
    """
    API基础URL
    
    从配置文件中获取当前环境的API域名
    """
    base_host = Config.get_api_host()
    api_prefix = Config.API_PREFIX
    return f"{base_host}{api_prefix}"


@pytest.fixture(scope="session")
def api_token():
    """
    API Token（Session级别，整个测试会话共享）
    
    使用方式：
    1. 从浏览器或登录接口获取Token，填写到 config/config.py 的 TEST_TOKEN 中
    2. Token会在整个测试会话中共享使用
    
    注意：
    - 如果Token过期，测试会失败并提示更新
    - 建议使用长期有效的测试账号
    """
    token = Config.get_token()
    
    if not token or token == "your_test_token_here":
        logger.warning("⚠️  API Token未配置！")
        logger.warning("请按以下步骤配置：")
        logger.warning("1. 登录测试环境，获取Token")
        logger.warning("2. 填写到 config/config.py 的 TEST_TOKEN['test'] 中")
        return ""
    
    logger.info(f"✅ 使用API Token（已配置）")
    logger.info(f"💡 提示：如果测试失败提示401/403，可能是Token已过期，请更新")
    
    return token


@pytest.fixture(scope="function")
def api_headers(api_token):
    """
    API请求头（每个测试函数一个实例）
    
    根据配置自动添加Authorization或Cookie
    """
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    
    if api_token:
        # 根据配置的Token类型添加请求头
        token_type = Config.TOKEN_CONFIG.get("type", "Bearer")
        if token_type == "Bearer":
            token_prefix = Config.TOKEN_CONFIG.get("token_prefix", "Bearer ")
            headers["Authorization"] = f"{token_prefix}{api_token}"
        elif token_type == "Cookie":
            headers["Cookie"] = api_token
    else:
        logger.warning("⚠️  请求头中未包含Token，接口可能返回401/403")
    
    return headers


# ==================== Pytest Hooks（钩子函数）====================

def pytest_runtest_setup(item):
    """每个测试用例执行前的钩子"""
    logger.info(f"\n{'='*60}")
    logger.info(f"开始执行: {item.nodeid}")
    logger.info(f"{'='*60}")


def pytest_runtest_teardown(item, nextitem):
    """每个测试用例执行后的钩子"""
    logger.info(f"{'='*60}")
    logger.info(f"结束执行: {item.nodeid}")
    logger.info(f"{'='*60}\n")


def pytest_collection_modifyitems(session, config, items):
    """
    测试用例收集完成后的钩子
    用于修改测试用例的执行顺序、添加标记等
    """
    logger.info(f"收集到 {len(items)} 个测试用例")
    
    # 为测试用例添加中文描述（解决中文乱码问题）
    for item in items:
        item.name = item.name.encode("utf-8").decode("unicode_escape")
        item._nodeid = item.nodeid.encode("utf-8").decode("unicode_escape")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    测试用例执行结果的钩子
    可以获取测试结果（pass/fail/skip）并进行自定义处理
    """
    outcome = yield
    report = outcome.get_result()
    
    # 只处理测试执行阶段（不包括setup和teardown）
    if report.when == "call":
        if report.passed:
            logger.info(f"✅ 测试通过: {item.name}")
        elif report.failed:
            logger.error(f"❌ 测试失败: {item.name}")
            logger.error(f"失败原因: {report.longreprtext}")
        elif report.skipped:
            logger.warning(f"⚠️  测试跳过: {item.name}")

