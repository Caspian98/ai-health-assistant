"""
Gunicorn配置文件 - 生产环境
"""
import os
import multiprocessing

# 服务器套接字
bind = f"0.0.0.0:{os.environ.get('PORT', '8000')}"
backlog = 2048

# 工作进程
workers = int(os.environ.get('GUNICORN_WORKERS', multiprocessing.cpu_count() * 2 + 1))
worker_class = "sync"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 50
preload_app = True
timeout = 30
keepalive = 2

# 重启
max_requests = 1000
max_requests_jitter = 50

# 日志
accesslog = "/var/log/child_health/access.log"
errorlog = "/var/log/child_health/error.log"
loglevel = os.environ.get('LOG_LEVEL', 'info').lower()
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# 进程命名
proc_name = 'child_health_app'

# 安全
limit_request_line = 4094
limit_request_fields = 100
limit_request_field_size = 8190

# 性能调优
worker_tmp_dir = '/dev/shm'
tmp_upload_dir = '/tmp'

# 钩子函数
def on_starting(server):
    """服务器启动时的钩子"""
    server.log.info("Starting Child Health AI Assistant")

def on_reload(server):
    """重载时的钩子"""
    server.log.info("Reloading Child Health AI Assistant")

def worker_int(worker):
    """工作进程中断时的钩子"""
    worker.log.info("Worker received INT or QUIT signal")

def pre_fork(server, worker):
    """fork工作进程前的钩子"""
    server.log.info(f"Worker spawned (pid: {worker.pid})")

def post_fork(server, worker):
    """fork工作进程后的钩子"""
    server.log.info(f"Worker spawned (pid: {worker.pid})")
    
    # 初始化应用特定的资源
    try:
        from app.services.cache_manager import warm_up_cache, schedule_cache_cleanup
        from app.services.ai_inference_optimizer import initialize_ai_optimizer
        
        # 预热缓存
        warm_up_cache()
        
        # 启动缓存清理
        schedule_cache_cleanup()
        
        # 初始化AI优化器
        initialize_ai_optimizer()
        
        server.log.info("Application resources initialized")
    except Exception as e:
        server.log.error(f"Failed to initialize application resources: {e}")

def worker_abort(worker):
    """工作进程异常终止时的钩子"""
    worker.log.info(f"Worker received SIGABRT signal (pid: {worker.pid})")

def pre_exec(server):
    """执行前的钩子"""
    server.log.info("Forked child, re-executing.")

def when_ready(server):
    """服务器准备就绪时的钩子"""
    server.log.info("Server is ready. Spawning workers")

def worker_exit(server, worker):
    """工作进程退出时的钩子"""
    server.log.info(f"Worker exited (pid: {worker.pid})")

def nworkers_changed(server, new_value, old_value):
    """工作进程数量变化时的钩子"""
    server.log.info(f"Number of workers changed from {old_value} to {new_value}")

def on_exit(server):
    """服务器退出时的钩子"""
    server.log.info("Shutting down Child Health AI Assistant")
    
    # 清理资源
    try:
        from app.services.ai_inference_optimizer import shutdown_ai_optimizer
        shutdown_ai_optimizer()
        server.log.info("Application resources cleaned up")
    except Exception as e:
        server.log.error(f"Failed to cleanup application resources: {e}")