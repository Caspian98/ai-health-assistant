"""
健康检查模块

提供应用健康状态监控功能
"""

import time
import psutil
import sqlite3
from typing import Dict, Any, List
from flask import current_app
from ..database import get_db, get_database_stats
from ..services.cache_manager import cache_manager
from ..services.ai_inference_optimizer import ai_optimizer


class HealthChecker:
    """健康检查器"""
    
    def __init__(self):
        self.checks = {
            'database': self._check_database,
            'cache': self._check_cache,
            'ai_service': self._check_ai_service,
            'memory': self._check_memory,
            'disk': self._check_disk,
            'system': self._check_system
        }
    
    def run_all_checks(self) -> Dict[str, Any]:
        """运行所有健康检查
        
        Returns:
            健康检查结果
        """
        results = {
            'status': 'healthy',
            'timestamp': time.time(),
            'checks': {},
            'summary': {
                'total_checks': len(self.checks),
                'passed': 0,
                'failed': 0,
                'warnings': 0
            }
        }
        
        overall_status = 'healthy'
        
        for check_name, check_func in self.checks.items():
            try:
                check_result = check_func()
                results['checks'][check_name] = check_result
                
                if check_result['status'] == 'healthy':
                    results['summary']['passed'] += 1
                elif check_result['status'] == 'warning':
                    results['summary']['warnings'] += 1
                    if overall_status == 'healthy':
                        overall_status = 'warning'
                else:  # unhealthy
                    results['summary']['failed'] += 1
                    overall_status = 'unhealthy'
                    
            except Exception as e:
                results['checks'][check_name] = {
                    'status': 'unhealthy',
                    'message': f'Check failed: {str(e)}',
                    'timestamp': time.time()
                }
                results['summary']['failed'] += 1
                overall_status = 'unhealthy'
        
        results['status'] = overall_status
        return results
    
    def run_single_check(self, check_name: str) -> Dict[str, Any]:
        """运行单个健康检查
        
        Args:
            check_name: 检查名称
            
        Returns:
            检查结果
        """
        if check_name not in self.checks:
            return {
                'status': 'unhealthy',
                'message': f'Unknown check: {check_name}',
                'timestamp': time.time()
            }
        
        try:
            return self.checks[check_name]()
        except Exception as e:
            return {
                'status': 'unhealthy',
                'message': f'Check failed: {str(e)}',
                'timestamp': time.time()
            }
    
    def _check_database(self) -> Dict[str, Any]:
        """检查数据库健康状态"""
        try:
            start_time = time.time()
            db = get_db()
            
            # 执行简单查询测试连接
            cursor = db.execute('SELECT 1')
            cursor.fetchone()
            
            # 获取数据库统计信息
            stats = get_database_stats()
            
            response_time = time.time() - start_time
            
            # 判断健康状态
            if response_time > 1.0:  # 响应时间超过1秒
                status = 'warning'
                message = f'Database response time is high: {response_time:.2f}s'
            else:
                status = 'healthy'
                message = 'Database is responding normally'
            
            return {
                'status': status,
                'message': message,
                'response_time': response_time,
                'stats': stats,
                'timestamp': time.time()
            }
            
        except Exception as e:
            return {
                'status': 'unhealthy',
                'message': f'Database connection failed: {str(e)}',
                'timestamp': time.time()
            }
    
    def _check_cache(self) -> Dict[str, Any]:
        """检查缓存健康状态"""
        try:
            start_time = time.time()
            
            # 测试缓存读写
            test_key = 'health_check_test'
            test_value = {'test': True, 'timestamp': time.time()}
            
            cache_manager.set(test_key, test_value, 60)
            retrieved_value = cache_manager.get(test_key)
            cache_manager.delete(test_key)
            
            response_time = time.time() - start_time
            
            if retrieved_value != test_value:
                return {
                    'status': 'unhealthy',
                    'message': 'Cache read/write test failed',
                    'timestamp': time.time()
                }
            
            # 获取缓存统计信息
            stats = cache_manager.get_stats()
            memory_usage = cache_manager.get_memory_usage()
            
            # 判断健康状态
            if memory_usage['total_mb'] > 100:  # 缓存使用超过100MB
                status = 'warning'
                message = f'Cache memory usage is high: {memory_usage["total_mb"]:.1f}MB'
            else:
                status = 'healthy'
                message = 'Cache is functioning normally'
            
            return {
                'status': status,
                'message': message,
                'response_time': response_time,
                'stats': stats,
                'memory_usage': memory_usage,
                'timestamp': time.time()
            }
            
        except Exception as e:
            return {
                'status': 'unhealthy',
                'message': f'Cache check failed: {str(e)}',
                'timestamp': time.time()
            }
    
    def _check_ai_service(self) -> Dict[str, Any]:
        """检查AI服务健康状态"""
        try:
            # 获取AI优化器统计信息
            stats = ai_optimizer.get_stats()
            
            # 判断健康状态
            if stats['average_response_time'] > 5.0:  # 平均响应时间超过5秒
                status = 'warning'
                message = f'AI service response time is high: {stats["average_response_time"]:.2f}s'
            elif stats['total_requests'] > 0 and stats['cache_hit_rate'] < 0.1:  # 缓存命中率过低
                status = 'warning'
                message = f'AI service cache hit rate is low: {stats["cache_hit_rate"]:.2%}'
            else:
                status = 'healthy'
                message = 'AI service is functioning normally'
            
            return {
                'status': status,
                'message': message,
                'stats': stats,
                'timestamp': time.time()
            }
            
        except Exception as e:
            return {
                'status': 'unhealthy',
                'message': f'AI service check failed: {str(e)}',
                'timestamp': time.time()
            }
    
    def _check_memory(self) -> Dict[str, Any]:
        """检查内存使用情况"""
        try:
            memory = psutil.virtual_memory()
            
            memory_usage = {
                'total_gb': memory.total / (1024**3),
                'available_gb': memory.available / (1024**3),
                'used_gb': memory.used / (1024**3),
                'percent': memory.percent
            }
            
            # 判断健康状态
            if memory.percent > 90:
                status = 'unhealthy'
                message = f'Memory usage is critical: {memory.percent:.1f}%'
            elif memory.percent > 80:
                status = 'warning'
                message = f'Memory usage is high: {memory.percent:.1f}%'
            else:
                status = 'healthy'
                message = f'Memory usage is normal: {memory.percent:.1f}%'
            
            return {
                'status': status,
                'message': message,
                'usage': memory_usage,
                'timestamp': time.time()
            }
            
        except Exception as e:
            return {
                'status': 'unhealthy',
                'message': f'Memory check failed: {str(e)}',
                'timestamp': time.time()
            }
    
    def _check_disk(self) -> Dict[str, Any]:
        """检查磁盘使用情况"""
        try:
            disk = psutil.disk_usage('/')
            
            disk_usage = {
                'total_gb': disk.total / (1024**3),
                'free_gb': disk.free / (1024**3),
                'used_gb': disk.used / (1024**3),
                'percent': (disk.used / disk.total) * 100
            }
            
            # 判断健康状态
            if disk_usage['percent'] > 95:
                status = 'unhealthy'
                message = f'Disk usage is critical: {disk_usage["percent"]:.1f}%'
            elif disk_usage['percent'] > 85:
                status = 'warning'
                message = f'Disk usage is high: {disk_usage["percent"]:.1f}%'
            else:
                status = 'healthy'
                message = f'Disk usage is normal: {disk_usage["percent"]:.1f}%'
            
            return {
                'status': status,
                'message': message,
                'usage': disk_usage,
                'timestamp': time.time()
            }
            
        except Exception as e:
            return {
                'status': 'unhealthy',
                'message': f'Disk check failed: {str(e)}',
                'timestamp': time.time()
            }
    
    def _check_system(self) -> Dict[str, Any]:
        """检查系统整体状态"""
        try:
            # CPU使用率
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # 负载平均值
            load_avg = psutil.getloadavg() if hasattr(psutil, 'getloadavg') else (0, 0, 0)
            
            # 进程信息
            process = psutil.Process()
            process_info = {
                'cpu_percent': process.cpu_percent(),
                'memory_percent': process.memory_percent(),
                'num_threads': process.num_threads(),
                'create_time': process.create_time()
            }
            
            system_info = {
                'cpu_percent': cpu_percent,
                'load_avg': load_avg,
                'process': process_info,
                'uptime': time.time() - process_info['create_time']
            }
            
            # 判断健康状态
            if cpu_percent > 90:
                status = 'warning'
                message = f'CPU usage is high: {cpu_percent:.1f}%'
            else:
                status = 'healthy'
                message = 'System is running normally'
            
            return {
                'status': status,
                'message': message,
                'system_info': system_info,
                'timestamp': time.time()
            }
            
        except Exception as e:
            return {
                'status': 'unhealthy',
                'message': f'System check failed: {str(e)}',
                'timestamp': time.time()
            }


# 全局健康检查器实例
health_checker = HealthChecker()


def get_health_status() -> Dict[str, Any]:
    """获取应用健康状态
    
    Returns:
        健康状态信息
    """
    return health_checker.run_all_checks()


def get_readiness_status() -> Dict[str, Any]:
    """获取应用就绪状态（用于Kubernetes就绪探针）
    
    Returns:
        就绪状态信息
    """
    # 只检查关键服务
    critical_checks = ['database', 'cache']
    
    results = {
        'status': 'ready',
        'timestamp': time.time(),
        'checks': {}
    }
    
    for check_name in critical_checks:
        check_result = health_checker.run_single_check(check_name)
        results['checks'][check_name] = check_result
        
        if check_result['status'] == 'unhealthy':
            results['status'] = 'not_ready'
    
    return results


def get_liveness_status() -> Dict[str, Any]:
    """获取应用存活状态（用于Kubernetes存活探针）
    
    Returns:
        存活状态信息
    """
    # 简单的存活检查
    try:
        # 检查应用是否能响应
        return {
            'status': 'alive',
            'timestamp': time.time(),
            'message': 'Application is alive'
        }
    except Exception as e:
        return {
            'status': 'dead',
            'timestamp': time.time(),
            'message': f'Application is not responding: {str(e)}'
        }