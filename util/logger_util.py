# coding = utf-8
"""
日志工具类
"""

import logging
import os
from datetime import datetime
from config.config import Config


class Logger:
    """日志工具类"""
    
    _instance = None
    _logger = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Logger, cls).__new__(cls)
            cls._instance._init_logger()
        return cls._instance
    
    def _init_logger(self):
        """初始化日志器"""
        self._logger = logging.getLogger("api_test")
        self._logger.setLevel(logging.DEBUG)
        
        # 避免重复添加handler
        if self._logger.handlers:
            return
        
        # 创建日志目录
        os.makedirs(Config.LOG_DIR, exist_ok=True)
        
        # 日志文件名（按日期）
        log_file = os.path.join(
            Config.LOG_DIR,
            f"api_test_{datetime.now().strftime('%Y%m%d')}.log"
        )
        
        # 文件处理器
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # 日志格式
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        self._logger.addHandler(file_handler)
        self._logger.addHandler(console_handler)
    
    def get_logger(self):
        """获取日志器"""
        return self._logger


def get_logger():
    """获取日志器实例"""
    return Logger().get_logger()


# 使用示例
if __name__ == '__main__':
    logger = get_logger()
    logger.info("这是一条信息日志")
    logger.debug("这是一条调试日志")
    logger.warning("这是一条警告日志")
    logger.error("这是一条错误日志")

