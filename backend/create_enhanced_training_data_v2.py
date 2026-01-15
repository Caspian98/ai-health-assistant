import pandas as pd
import jieba
import re

# 创建更丰富的训练数据，特别增加健康咨询样本
training_data = [
    # 信息查询类 (info_general) - 增加更多健康咨询样本
    ("血压正常值是多少", "info_general"),
    ("什么是高血压", "info_general"),
    ("糖尿病有哪些症状", "info_general"),
    ("我最近体检发现血压偏高，请问如何治疗", "info_general"),
    ("体检发现血糖异常，应该注意什么", "info_general"),
    ("医生说我心律不齐，请问严重吗", "info_general"),
    ("体检报告显示胆固醇高，如何调理", "info_general"),
    ("检查发现轻微脂肪肝，需要治疗吗", "info_general"),
    ("体检发现血压偏高，同时有轻微的心律不齐症状，医生建议我调整饮食和增加运动，请问具体应该如何制定治疗和康复计划", "info_general"),
    ("最近体检发现尿酸偏高，请问如何降尿酸", "info_general"),
    ("体检报告说肝功能异常，咨询一下严重程度", "info_general"),
    ("检查出来甲状腺结节，请问需要手术吗", "info_general"),
    ("体检发现血压160/95，心律不齐，请问如何治疗", "info_general"),
    ("医生建议我调整饮食和运动，具体怎么做", "info_general"),
    ("体检结果显示多项异常，咨询治疗方案", "info_general"),
    ("检查发现血脂高，请问如何改善", "info_general"),
    ("体检报告有问题，咨询医生建议", "info_general"),
    ("最近检查发现问题，请问严重吗", "info_general"),
    ("体检异常指标咨询", "info_general"),
    ("健康检查发现异常，如何处理", "info_general"),
    
    # 报告上传类 (report_upload) - 明确上传动作
    ("我想上传体检报告", "report_upload"),
    ("如何上传检查结果", "report_upload"),
    ("上传报告", "report_upload"),
    ("我有一份血常规报告，帮我分析一下", "report_upload"),
    ("想要分析我的体检单", "report_upload"),
    ("帮我看看这个检查报告", "report_upload"),
    ("我的化验单结果，请帮忙解读", "report_upload"),
    ("体检报告解读", "report_upload"),
    ("检查结果分析", "report_upload"),
    ("医院给的报告单，帮我看看", "report_upload"),
    ("分析我的体检报告", "report_upload"),
    ("解读这份检查单", "report_upload"),
    ("帮我分析血常规", "report_upload"),
    ("看看我的化验结果", "report_upload"),
    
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
    
    # 紧急症状类 (urgent_symptom)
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

def preprocess_text(text):
    # 使用jieba进行中文分词
    words = jieba.cut(text)
    return ' '.join(words)

# 创建DataFrame
df = pd.DataFrame(training_data, columns=['text', 'intent'])
df['processed_text'] = df['text'].apply(preprocess_text)

# 保存到CSV文件
df.to_csv('enhanced_training_data_v2.csv', index=False, encoding='utf-8')
print(f"已创建增强训练数据v2，共{len(df)}条记录")
print(f"意图分布:\n{df['intent'].value_counts()}")