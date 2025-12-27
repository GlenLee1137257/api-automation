import requests
import time
import json
import os
from datetime import datetime
from util.logger_util import get_logger
from config.config import Config

logger = get_logger()


"""
Http工具类封装（优化版）
支持日志记录、重试机制、超时设置
"""

class RequestUtil:

    def __init__(self):
        self.timeout = Config.REQUEST_TIMEOUT
        self.retry_config = Config.RETRY_CONFIG
        # 确保日志目录存在
        self.log_dir = Config.LOG_DIR
        os.makedirs(self.log_dir, exist_ok=True)
        # JSON日志专用目录
        self.json_log_dir = os.path.join(self.log_dir, "json")
        os.makedirs(self.json_log_dir, exist_ok=True)

    def request(self, url, method, headers=None, param=None, content_type=None):
        """
        通用请求工具类（支持重试）
        :param url: 请求URL
        :param method: 请求方法（get/post/put/delete）
        :param headers: 请求头
        :param param: 请求参数
        :param content_type: 内容类型（application/json/application/x-www-form-urlencoded）
        :return: 响应JSON数据
        """
        max_retries = self.retry_config.get("max_retries", 3)
        retry_delay = self.retry_config.get("retry_delay", 1)
        
        for attempt in range(max_retries):
            try:
                # 记录请求信息
                logger.info(f"[请求] {method.upper()} {url}")
                if headers:
                    logger.debug(f"[请求头] {headers}")
                if param:
                    logger.debug(f"[请求参数] {param}")
                
                start_time = time.time()
                
                # 执行请求
                if method.lower() == 'get':
                    response = requests.get(
                        url=url,
                        params=param,
                        headers=headers,
                        timeout=self.timeout
                    )
                elif method.lower() == 'post':
                    if content_type == 'application/json' or (headers and headers.get('Content-Type') == 'application/json'):
                        response = requests.post(
                            url=url,
                            json=param,
                            headers=headers,
                            timeout=self.timeout
                        )
                    else:
                        response = requests.post(
                            url=url,
                            data=param,
                            headers=headers,
                            timeout=self.timeout
                        )
                elif method.lower() == 'put':
                    if content_type == 'application/json' or (headers and headers.get('Content-Type') == 'application/json'):
                        response = requests.put(
                            url=url,
                            json=param,
                            headers=headers,
                            timeout=self.timeout
                        )
                    else:
                        response = requests.put(
                            url=url,
                            data=param,
                            headers=headers,
                            timeout=self.timeout
                        )
                elif method.lower() == 'delete':
                    response = requests.delete(
                        url=url,
                        params=param,
                        headers=headers,
                        timeout=self.timeout
                    )
                else:
                    logger.error(f"不支持的HTTP方法: {method}")
                    return None
                
                # 计算响应时间
                cost_time = time.time() - start_time
                
                # 记录响应信息
                logger.info(f"[响应] 状态码: {response.status_code}, 耗时: {cost_time:.2f}s")
                
                # 检查HTTP状态码
                if response.status_code >= 500 and attempt < max_retries - 1:
                    logger.warning(f"服务器错误 {response.status_code}，{retry_delay}秒后重试（第{attempt + 1}次）...")
                    time.sleep(retry_delay)
                    continue
                
                # 解析响应
                try:
                    result = response.json()
                    logger.debug(f"[响应数据] {result}")
                    
                    # 保存JSON格式日志（方便复制到Apifox）
                    self._save_json_log(url, method, headers, param, response, result, cost_time)
                    
                    return result
                except ValueError:
                    logger.error(f"[响应解析失败] 响应内容: {response.text[:200]}")
                    error_result = {
                        "code": -1,
                        "message": "响应解析失败",
                        "data": response.text
                    }
                    # 即使解析失败也保存日志
                    self._save_json_log(url, method, headers, param, response, error_result, cost_time)
                    return error_result
                    
            except requests.exceptions.Timeout:
                if attempt < max_retries - 1:
                    logger.warning(f"请求超时，{retry_delay}秒后重试（第{attempt + 1}次）...")
                    time.sleep(retry_delay)
                    continue
                else:
                    logger.error(f"请求超时，已重试{max_retries}次")
                    return {
                        "code": -1,
                        "message": "请求超时",
                        "data": None
                    }
            except requests.exceptions.ConnectionError:
                if attempt < max_retries - 1:
                    logger.warning(f"连接错误，{retry_delay}秒后重试（第{attempt + 1}次）...")
                    time.sleep(retry_delay)
                    continue
                else:
                    logger.error(f"连接错误，已重试{max_retries}次")
                    return {
                        "code": -1,
                        "message": "连接错误",
                        "data": None
                    }
            except Exception as e:
                logger.error(f"HTTP请求异常: {e}")
                if attempt < max_retries - 1:
                    logger.warning(f"{retry_delay}秒后重试（第{attempt + 1}次）...")
                    time.sleep(retry_delay)
                    continue
                else:
                    return {
                        "code": -1,
                        "message": f"请求异常: {str(e)}",
                        "data": None
                    }
        
        return None
    
    def _save_json_log(self, url, method, headers, param, response, response_data, cost_time):
        """
        保存JSON格式的请求日志（方便复制到Apifox调试）
        
        :param url: 请求URL
        :param method: 请求方法
        :param headers: 请求头
        :param param: 请求参数
        :param response: requests响应对象
        :param response_data: 解析后的响应数据
        :param cost_time: 响应耗时
        """
        try:
            # 处理请求参数（区分GET的params和POST的body）
            request_params = None
            request_body = None
            
            if method.lower() == 'get':
                request_params = param if param else {}
            else:
                # POST/PUT等方法的body
                request_body = param if param else {}
            
            # 构建日志数据（格式优化，方便Apifox使用）
            log_data = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "request": {
                    "method": method.upper(),
                    "url": url,
                    "headers": dict(headers) if headers else {},
                    "params": request_params,  # GET请求的查询参数
                    "body": request_body        # POST/PUT请求的请求体
                },
                "response": {
                    "status_code": response.status_code,
                    "headers": dict(response.headers),
                    "data": response_data,
                    "raw_text": response.text[:1000] if len(response.text) > 1000 else response.text,  # 保留原始响应文本（前1000字符）
                    "cost_time_seconds": round(cost_time, 3)
                },
                "apifox_import": {
                    "method": method.upper(),
                    "url": url,
                    "headers": self._format_headers_for_apifox(headers),
                    "params": request_params,
                    "body": request_body,
                    "body_type": "json" if (headers and headers.get('Content-Type') == 'application/json') else "form-data"
                }
            }
            
            # 生成日志文件名（包含时间戳，避免覆盖）
            timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]  # 精确到毫秒
            # 从URL中提取接口路径作为文件名的一部分
            url_parts = url.split('?')[0].split('/')
            url_path = url_parts[-1] if url_parts[-1] else (url_parts[-2] if len(url_parts) > 1 else "api")
            # 限制文件名长度
            if len(url_path) > 30:
                url_path = url_path[:30]
            log_filename = f"api_request_{url_path}_{timestamp_str}.json"
            log_filepath = os.path.join(self.json_log_dir, log_filename)
            
            # 保存JSON文件（格式化，方便阅读）
            with open(log_filepath, 'w', encoding='utf-8') as f:
                json.dump(log_data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"📄 JSON日志已保存: {log_filename} (可在Apifox中导入)")
            
        except Exception as e:
            logger.warning(f"保存JSON日志失败: {e}")
    
    def _format_headers_for_apifox(self, headers):
        """
        格式化请求头，方便Apifox批量编辑使用
        
        :param headers: 原始请求头字典
        :return: 格式化后的字符串（Apifox批量编辑格式）
        """
        if not headers:
            return ""
        
        # Apifox批量编辑格式：每行一个 header_name: header_value
        formatted_lines = []
        for key, value in headers.items():
            formatted_lines.append(f"{key}: {value}")
        
        return "\n".join(formatted_lines)


if __name__ == '__main__':
    # url = "https://api.xdclass.net/pub/api/v1/web/all_category"
    # r = RequestUtil()
    # result = r.request(url, 'get')
    # print(result)

    url = "https://api.xdclass.net/pub/api/v1/web/web_login"
    r = RequestUtil()
    data = {"phone": "13113777555", "pwd": "1234567890"}
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    result = r.request(url, 'post', param=data, headers=headers)
    print(result)


