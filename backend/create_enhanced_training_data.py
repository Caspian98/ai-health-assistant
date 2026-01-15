import pandas as pd
import jieba
import re

# 创建更丰富的训练数据
training_data = [
    # 信息查询类 (info_general)
    ("血压正常值是多少", "info_general"),
    ("什么是高血压", "info_general"),
    ("糖尿病有哪些症状", "info_general"),
    ("正常心率范围", "info_general"),
    ("胆固醇标准值", "info_general"),
    ("血糖正常范围是什么", "info_general"),
    ("高血脂的危害", "info_general"),
    ("贫血的表现有哪些", "info_general"),
    ("甲状腺功能异常症状", "info_general"),
    ("肝功能指标含义", "info_general"),
    
    # 报告上传类 (report_upload)
    ("我想上传体检报告", "report_upload"),
    ("如何上传检查结果", "report_upload"),
    ("上传报告", "report_upload"),
    ("我有一份血常规报告", "report_upload"),
    ("想要分析我的体检单", "report_upload"),
    ("帮我看看这个检查报告", "report_upload"),
    ("我的化验单结果", "report_upload"),
    ("体检报告解读", "report_upload"),
    ("检查结果分析", "report_upload"),
    ("医院给的报告单", "report_upload"),
    
    # 饮食建议类 (advice_diet)
    ("糖尿病患者应该吃什么", "advice_diet"),
    ("高血压饮食注意事项", "advice_diet"),
    ("降血脂的食物", "advice_diet"),
    ("减肥期间吃什么好", "advice_diet"),
    ("心脏病人的饮食", "advice_diet"),
    ("高尿酸不能吃什么", "advice_diet"),
    ("贫血吃什么补血", "advice_diet"),
    ("胆固醇高的饮食禁忌", "advice_diet"),
    ("营养搭配建议", "advice_diet"),
    ("健康食谱推荐", "advice_diet"),
    
    # 运动建议类 (advice_exercise)
    ("适合糖尿病的运动", "advice_exercise"),
    ("高血压患者如何运动", "advice_exercise"),
    ("减肥运动计划", "advice_exercise"),
    ("心脏病人能做什么运动", "advice_exercise"),
    ("老年人适合的锻炼", "advice_exercise"),
    ("颈椎病康复训练", "advice_exercise"),
    ("腰椎间盘突出运动", "advice_exercise"),
    ("关节炎患者运动指导", "advice_exercise"),
    ("产后恢复运动", "advice_exercise"),
    ("办公室健身操", "advice_exercise"),
    
    # 紧急情况类 (urgent_symptom)
    ("胸痛怎么办", "urgent_symptom"),
    ("突然头晕", "urgent_symptom"),
    ("呼吸困难", "urgent_symptom"),
    ("高烧不退", "urgent_symptom"),
    ("严重腹痛", "urgent_symptom"),
    ("大量出血", "urgent_symptom"),
    ("过敏反应严重", "urgent_symptom"),
    ("突然昏厥", "urgent_symptom"),
    ("心跳过快", "urgent_symptom"),
    ("中暑症状", "urgent_symptom"),
    
    # 系统帮助类 (system_help)
    ("如何使用这个系统", "system_help"),
    ("功能介绍", "system_help"),
    ("使用帮助", "system_help"),
    ("操作指南", "system_help"),
    ("怎么查看历史记录", "system_help"),
    ("如何修改个人信息", "system_help"),
    ("联系客服", "system_help"),
    ("意见反馈", "system_help"),
    ("账户设置", "system_help"),
    ("隐私政策", "system_help")
]

# 文本预处理函数
def preprocess_text(text):
    text = re.sub(r'[^\w\s]', '', text)
    words = jieba.cut(text)
    return ' '.join(words)

# 创建DataFrame
df = pd.DataFrame(training_data, columns=['text', 'intent'])
df['processed_text'] = df['text'].apply(preprocess_text)

# 保存训练数据
df.to_csv('enhanced_training_data.csv', index=False, encoding='utf-8')
print(f"已创建增强训练数据，共{len(df)}条记录")
print(f"意图分布:\n{df['intent'].value_counts()}")