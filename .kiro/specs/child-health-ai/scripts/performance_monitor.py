#!/usr/bin/env python3
"""
性能监控脚本

监控应用性能指标并生成报告
"""

import time
import json
import requests
import psutil
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Any
import argparse
import sys
import os

class PerformanceMonitor:
    """性能监控器"""
    
    def __init__(self, app_url: str = "http://localhost:8000", db_path: str = "child_health.db"):
        self.app_url = app_url.rstrip('/')
        self.db_path = db_path
        self.metrics = []
    
    def collect_system_metrics(self) -> Dict[str, Any]:
        """收集系统性能指标"""
        # CPU使用率
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_count = psutil.cpu_count()
        
        # 内存使用情况
        memory = psutil.virtual_memory()
        
        # 磁盘使用情况
        disk = psutil.disk_usage('/')
        
        # 网络统计
        network = psutil.net_io_counters()
        
        return {
            'timestamp': time.time(),
            'cpu': {
                'percent': cpu_percent,
                'count': cpu_count,
                'load_avg': psutil.getloadavg() if hasattr(psutil, 'getloadavg') else [0, 0, 0]
            },
            'memory': {
                'total_gb': memory.total / (1024**3),
                'available_gb': memory.available / (1024**3),
                'used_gb': memory.used / (1024**3),
                'percent': memory.percent
            },
            'disk': {
                'total_gb': disk.total / (1024**3),
                'free_gb': disk.free / (1024**3),
                'used_gb': disk.used / (1024**3),
                'percent': (disk.used / disk.total) * 100
            },
            'network': {
                'bytes_sent': network.bytes_sent,
                'bytes_recv': network.bytes_recv,
                'packets_sent': network.packets_sent,
                'packets_recv': network.packets_recv
            }
        }
    
    def collect_app_metrics(self) -> Dict[str, Any]:
        """收集应用性能指标"""
        try:
            # 健康检查响应时间
            start_time = time.time()
            response = requests.get(f"{self.app_url}/health", timeout=10)
            health_response_time = time.time() - start_time
            
            health_data = response.json() if response.status_code == 200 else {}
            
            # API响应时间测试
            api_response_times = {}
            test_endpoints = [
                '/api/children',
                '/api/chat',
                '/api/progress'
            ]
            
            for endpoint in test_endpoints:
                try:
                    start_time = time.time()
                    test_response = requests.get(f"{self.app_url}{endpoint}", timeout=5)
                    response_time = time.time() - start_time
                    api_response_times[endpoint] = {
                        'response_time': response_time,
                        'status_code': test_response.status_code
                    }
                except Exception as e:
                    api_response_times[endpoint] = {
                        'response_time': None,
                        'error': str(e)
                    }
            
            return {
                'timestamp': time.time(),
                'health_check': {
                    'response_time': health_response_time,
                    'status_code': response.status_code,
                    'data': health_data
                },
                'api_endpoints': api_response_times
            }
            
        except Exception as e:
            return {
                'timestamp': time.time(),
                'error': str(e)
            }
    
    def collect_database_metrics(self) -> Dict[str, Any]:
        """收集数据库性能指标"""
        try:
            if not os.path.exists(self.db_path):
                return {'error': 'Database file not found'}
            
            # 数据库文件大小
            db_size = os.path.getsize(self.db_path)
            
            # 连接数据库并获取统计信息
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 表统计信息
            tables_stats = {}
            tables = ['children', 'growth_records', 'progress_tracking']
            
            for table in tables:
                try:
                    cursor.execute(f'SELECT COUNT(*) FROM {table}')
                    count = cursor.fetchone()[0]
                    tables_stats[table] = {'count': count}
                except sqlite3.OperationalError:
                    tables_stats[table] = {'count': 0, 'error': 'Table not found'}
            
            # 数据库性能测试
            start_time = time.time()
            cursor.execute('SELECT 1')
            cursor.fetchone()
            query_response_time = time.time() - start_time
            
            conn.close()
            
            return {
                'timestamp': time.time(),
                'database_size_mb': db_size / (1024 * 1024),
                'tables': tables_stats,
                'query_response_time': query_response_time
            }
            
        except Exception as e:
            return {
                'timestamp': time.time(),
                'error': str(e)
            }
    
    def run_performance_test(self, duration: int = 60, interval: int = 5) -> List[Dict[str, Any]]:
        """运行性能测试
        
        Args:
            duration: 测试持续时间（秒）
            interval: 采样间隔（秒）
            
        Returns:
            性能指标列表
        """
        print(f"Starting performance monitoring for {duration} seconds...")
        
        start_time = time.time()
        end_time = start_time + duration
        
        metrics = []
        
        while time.time() < end_time:
            print(f"Collecting metrics... ({len(metrics) + 1})")
            
            # 收集所有指标
            system_metrics = self.collect_system_metrics()
            app_metrics = self.collect_app_metrics()
            db_metrics = self.collect_database_metrics()
            
            combined_metrics = {
                'timestamp': time.time(),
                'system': system_metrics,
                'application': app_metrics,
                'database': db_metrics
            }
            
            metrics.append(combined_metrics)
            
            # 等待下一次采样
            time.sleep(interval)
        
        print(f"Performance monitoring completed. Collected {len(metrics)} samples.")
        return metrics
    
    def generate_report(self, metrics: List[Dict[str, Any]]) -> Dict[str, Any]:
        """生成性能报告
        
        Args:
            metrics: 性能指标列表
            
        Returns:
            性能报告
        """
        if not metrics:
            return {'error': 'No metrics data available'}
        
        # 计算统计信息
        cpu_usage = [m['system']['cpu']['percent'] for m in metrics if 'system' in m]
        memory_usage = [m['system']['memory']['percent'] for m in metrics if 'system' in m]
        
        health_response_times = []
        for m in metrics:
            if 'application' in m and 'health_check' in m['application']:
                rt = m['application']['health_check'].get('response_time')
                if rt is not None:
                    health_response_times.append(rt)
        
        db_response_times = []
        for m in metrics:
            if 'database' in m and 'query_response_time' in m['database']:
                rt = m['database']['query_response_time']
                if rt is not None:
                    db_response_times.append(rt)
        
        def calculate_stats(values: List[float]) -> Dict[str, float]:
            if not values:
                return {'min': 0, 'max': 0, 'avg': 0, 'count': 0}
            
            return {
                'min': min(values),
                'max': max(values),
                'avg': sum(values) / len(values),
                'count': len(values)
            }
        
        report = {
            'summary': {
                'test_duration': metrics[-1]['timestamp'] - metrics[0]['timestamp'],
                'sample_count': len(metrics),
                'start_time': datetime.fromtimestamp(metrics[0]['timestamp']).isoformat(),
                'end_time': datetime.fromtimestamp(metrics[-1]['timestamp']).isoformat()
            },
            'system_performance': {
                'cpu_usage': calculate_stats(cpu_usage),
                'memory_usage': calculate_stats(memory_usage)
            },
            'application_performance': {
                'health_check_response_time': calculate_stats(health_response_times)
            },
            'database_performance': {
                'query_response_time': calculate_stats(db_response_times)
            },
            'recommendations': self._generate_recommendations(metrics)
        }
        
        return report
    
    def _generate_recommendations(self, metrics: List[Dict[str, Any]]) -> List[str]:
        """生成性能优化建议"""
        recommendations = []
        
        # 分析CPU使用率
        cpu_usage = [m['system']['cpu']['percent'] for m in metrics if 'system' in m]
        if cpu_usage and sum(cpu_usage) / len(cpu_usage) > 80:
            recommendations.append("CPU使用率较高，建议增加服务器资源或优化代码")
        
        # 分析内存使用率
        memory_usage = [m['system']['memory']['percent'] for m in metrics if 'system' in m]
        if memory_usage and sum(memory_usage) / len(memory_usage) > 85:
            recommendations.append("内存使用率较高，建议增加内存或优化缓存策略")
        
        # 分析响应时间
        health_response_times = []
        for m in metrics:
            if 'application' in m and 'health_check' in m['application']:
                rt = m['application']['health_check'].get('response_time')
                if rt is not None:
                    health_response_times.append(rt)
        
        if health_response_times and sum(health_response_times) / len(health_response_times) > 1.0:
            recommendations.append("应用响应时间较慢，建议优化数据库查询和缓存策略")
        
        # 分析数据库性能
        db_response_times = []
        for m in metrics:
            if 'database' in m and 'query_response_time' in m['database']:
                rt = m['database']['query_response_time']
                if rt is not None:
                    db_response_times.append(rt)
        
        if db_response_times and sum(db_response_times) / len(db_response_times) > 0.1:
            recommendations.append("数据库查询较慢，建议添加索引或优化查询语句")
        
        if not recommendations:
            recommendations.append("系统性能良好，无需特别优化")
        
        return recommendations
    
    def save_report(self, report: Dict[str, Any], filename: str = None):
        """保存性能报告"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"performance_report_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"Performance report saved to: {filename}")


def main():
    parser = argparse.ArgumentParser(description='儿童健康AI助手性能监控工具')
    parser.add_argument('--url', default='http://localhost:8000', help='应用URL')
    parser.add_argument('--db', default='child_health.db', help='数据库文件路径')
    parser.add_argument('--duration', type=int, default=60, help='监控持续时间（秒）')
    parser.add_argument('--interval', type=int, default=5, help='采样间隔（秒）')
    parser.add_argument('--output', help='输出文件名')
    
    args = parser.parse_args()
    
    monitor = PerformanceMonitor(args.url, args.db)
    
    try:
        # 运行性能测试
        metrics = monitor.run_performance_test(args.duration, args.interval)
        
        # 生成报告
        report = monitor.generate_report(metrics)
        
        # 保存报告
        monitor.save_report(report, args.output)
        
        # 显示摘要
        print("\n=== 性能监控摘要 ===")
        print(f"测试时长: {report['summary']['test_duration']:.1f} 秒")
        print(f"采样次数: {report['summary']['sample_count']}")
        
        if 'system_performance' in report:
            cpu_stats = report['system_performance']['cpu_usage']
            memory_stats = report['system_performance']['memory_usage']
            print(f"CPU使用率: 平均 {cpu_stats['avg']:.1f}%, 最高 {cpu_stats['max']:.1f}%")
            print(f"内存使用率: 平均 {memory_stats['avg']:.1f}%, 最高 {memory_stats['max']:.1f}%")
        
        if 'application_performance' in report:
            health_stats = report['application_performance']['health_check_response_time']
            if health_stats['count'] > 0:
                print(f"健康检查响应时间: 平均 {health_stats['avg']:.3f}s, 最慢 {health_stats['max']:.3f}s")
        
        print("\n=== 优化建议 ===")
        for rec in report['recommendations']:
            print(f"- {rec}")
        
    except KeyboardInterrupt:
        print("\n监控被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"监控过程中发生错误: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()