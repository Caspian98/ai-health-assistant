import logging
import logging.handlers
import os
from datetime import datetime

def setup_evaluation_logger():
    """设置Prompt评估专用日志记录器"""
    
    # 创建日志目录（如果不存在）
    # 修改硬编码路径
    log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
    os.makedirs(log_dir, exist_ok=True)
    
    # 创建评估日志记录器
    eval_logger = logging.getLogger('prompt_evaluation')
    eval_logger.setLevel(logging.INFO)
    
    # 避免重复添加处理器
    if eval_logger.handlers:
        return eval_logger
    
    # 创建文件处理器
    log_file = os.path.join(log_dir, 'prompt_evaluation.log')
    file_handler = logging.handlers.RotatingFileHandler(
        log_file, 
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    
    # 创建控制台处理器
    console_handler = logging.StreamHandler()
    
    # 设置日志格式
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    # 添加处理器到日志记录器
    eval_logger.addHandler(file_handler)
    eval_logger.addHandler(console_handler)
    
    return eval_logger

def log_evaluation_result(template_name, scenario, evaluation_result):
    """记录评估结果的便捷函数"""
    logger = setup_evaluation_logger()
    
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'template_name': template_name,
        'scenario': scenario,
        'total_score': evaluation_result.get('score', 0),
        'dimension_scores': evaluation_result.get('scores', {}),
        'feedback': evaluation_result.get('feedback', ''),
        'suggestions': evaluation_result.get('suggestions', []),
        'is_fallback': evaluation_result.get('is_fallback', False)
    }
    
    # 记录详细信息
    logger.info(f"=== 模板评估结果 ===")
    logger.info(f"模板名称: {template_name}")
    logger.info(f"应用场景: {scenario}")
    logger.info(f"总体评分: {evaluation_result.get('score', 0):.3f}")
    
    # 记录各维度得分
    scores = evaluation_result.get('scores', {})
    for dimension, score in scores.items():
        logger.info(f"  {dimension}: {score:.3f}")
    
    # 记录反馈和建议
    if evaluation_result.get('feedback'):
        logger.info(f"评估反馈: {evaluation_result['feedback']}")
    
    if evaluation_result.get('suggestions'):
        logger.info(f"改进建议: {'; '.join(evaluation_result['suggestions'])}")
    
    if evaluation_result.get('is_fallback'):
        logger.warning("注意: 此结果为默认评估结果（API调用失败）")
    
    logger.info(f"=== 评估完成 ===")
    logger.info("")  # 空行分隔