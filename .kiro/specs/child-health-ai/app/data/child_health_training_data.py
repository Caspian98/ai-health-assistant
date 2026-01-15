"""
儿童健康意图识别训练数据生成器
"""
import json
import os
from datetime import datetime
from typing import List, Dict


class ChildHealthTrainingDataGenerator:
    """儿童健康训练数据生成器"""
    
    def __init__(self):
        self.training_data = []
    
    def generate_comprehensive_dataset(self) -> List[Dict]:
        """
        生成全面的儿童健康训练数据集
        
        Returns:
            list: 训练数据集
        """
        dataset = []
        
        # 生长发育相关数据
        growth_data = self._generate_growth_development_data()
        dataset.extend(growth_data)
        
        # 营养喂养相关数据
        nutrition_data = self._generate_nutrition_feeding_data()
        dataset.extend(nutrition_data)
        
        # 行为心理相关数据
        behavior_data = self._generate_behavior_psychology_data()
        dataset.extend(behavior_data)
        
        # 安全预防相关数据
        safety_data = self._generate_safety_prevention_data()
        dataset.extend(safety_data)
        
        # 学习教育相关数据
        learning_data = self._generate_learning_education_data()
        dataset.extend(learning_data)
        
        # 睡眠习惯相关数据
        sleep_data = self._generate_sleep_habits_data()
        dataset.extend(sleep_data)
        
        # 社交技能相关数据
        social_data = self._generate_social_skills_data()
        dataset.extend(social_data)
        
        # 青春期变化相关数据
        puberty_data = self._generate_puberty_changes_data()
        dataset.extend(puberty_data)
        
        # 家长指导相关数据
        guidance_data = self._generate_parent_guidance_data()
        dataset.extend(guidance_data)
        
        # 紧急情况相关数据
        emergency_data = self._generate_emergency_data()
        dataset.extend(emergency_data)
        
        return dataset
    
    def _generate_growth_development_data(self) -> List[Dict]:
        """生成生长发育相关训练数据"""
        samples = [
            # 身高体重相关
            "我家宝宝8个月了，还不会坐，是不是发育迟缓？",
            "孩子身高比同龄人矮，需要补充什么营养吗？",
            "3岁孩子体重偏轻，怎么办？",
            "宝宝体重增长太快，会不会有问题？",
            "孩子身高体重都在正常范围内吗？",
            
            # 运动发育相关
            "宝宝什么时候会走路？",
            "孩子2岁了还不会说话，正常吗？",
            "宝宝精细动作发育慢怎么办？",
            "孩子运动能力比同龄人差，需要训练吗？",
            "宝宝什么时候能自己吃饭？",
            
            # 牙齿发育相关
            "宝宝什么时候开始出牙是正常的？",
            "孩子出牙晚是缺钙吗？",
            "宝宝长牙期间总是哭闹怎么办？",
            "孩子什么时候开始换牙？",
            "宝宝牙齿长得不整齐需要矫正吗？",
            
            # 青春期发育相关
            "孩子12岁了还没有发育的迹象，正常吗？",
            "女儿胸部开始发育了，需要注意什么？",
            "儿子变声期声音很难听，会恢复吗？",
            "孩子青春期长痘痘怎么办？",
            "青春期孩子长高很快，需要补充营养吗？"
        ]
        
        return [{'text': sample, 'intent': 'growth_development', 'intent_code': 1001, 'age_group': 'all'} 
                for sample in samples]
    
    def _generate_nutrition_feeding_data(self) -> List[Dict]:
        """生成营养喂养相关训练数据"""
        samples = [
            # 婴儿喂养相关
            "6个月宝宝可以添加什么辅食？",
            "宝宝不爱喝奶粉怎么办？",
            "母乳喂养到什么时候比较好？",
            "宝宝辅食过敏怎么办？",
            "断奶后宝宝营养够吗？",
            
            # 幼儿饮食相关
            "孩子挑食不爱吃蔬菜怎么办？",
            "宝宝总是要吃零食，怎么控制？",
            "孩子不爱吃饭，每次都要追着喂？",
            "宝宝可以吃大人的饭菜吗？",
            "孩子爱吃甜食，会影响健康吗？",
            
            # 营养补充相关
            "孩子缺钙需要补充钙片吗？",
            "宝宝需要补充维生素D吗？",
            "孩子贫血需要吃什么补血？",
            "宝宝缺锌有什么表现？",
            "孩子营养不良怎么调理？",
            
            # 过敏相关
            "宝宝对牛奶过敏，可以喝什么？",
            "孩子对鸡蛋过敏，怎么补充蛋白质？",
            "宝宝食物过敏有什么症状？",
            "如何预防宝宝食物过敏？",
            "孩子过敏体质饮食要注意什么？"
        ]
        
        return [{'text': sample, 'intent': 'nutrition_feeding', 'intent_code': 1002, 'age_group': '0-6'} 
                for sample in samples]
    
    def _generate_behavior_psychology_data(self) -> List[Dict]:
        """生成行为心理相关训练数据"""
        samples = [
            # 情绪行为相关
            "孩子总是发脾气哭闹怎么办？",
            "宝宝分离焦虑严重，怎么缓解？",
            "孩子很任性不听话怎么办？",
            "宝宝总是粘着妈妈，正常吗？",
            "孩子情绪波动很大，怎么引导？",
            
            # 性格特点相关
            "3岁孩子很内向不爱说话，正常吗？",
            "孩子胆小害怕，如何建立自信？",
            "宝宝很活泼好动，是多动症吗？",
            "孩子太敏感容易哭，怎么办？",
            "宝宝性格很倔强，怎么教育？",
            
            # 注意力相关
            "孩子注意力不集中，是多动症吗？",
            "宝宝做事情没有耐心怎么办？",
            "孩子上课总是走神，怎么提高专注力？",
            "宝宝玩玩具三分钟热度，正常吗？",
            "如何培养孩子的专注力？",
            
            # 心理健康相关
            "孩子最近情绪低落，怎么办？",
            "宝宝总是说害怕，是心理问题吗？",
            "孩子有强迫行为，需要看医生吗？",
            "宝宝自信心不足，怎么鼓励？",
            "孩子有攻击性行为，怎么纠正？"
        ]
        
        return [{'text': sample, 'intent': 'behavior_psychology', 'intent_code': 1003, 'age_group': 'all'} 
                for sample in samples]
    
    def _generate_safety_prevention_data(self) -> List[Dict]:
        """生成安全预防相关训练数据"""
        samples = [
            # 疫苗接种相关
            "宝宝需要打哪些疫苗？",
            "孩子疫苗接种时间表是什么？",
            "宝宝打疫苗后发烧正常吗？",
            "孩子漏打了疫苗怎么办？",
            "疫苗有副作用吗？",
            
            # 意外伤害预防
            "如何预防孩子溺水？",
            "宝宝学走路怎么防止摔伤？",
            "孩子玩耍时如何避免意外？",
            "家里需要做哪些安全措施？",
            "宝宝爬高爬低很危险怎么办？",
            
            # 中毒预防
            "孩子误食了清洁剂怎么办？",
            "宝宝吃了不该吃的东西怎么处理？",
            "如何预防孩子误食药物？",
            "家里的危险物品怎么收纳？",
            "宝宝什么都往嘴里放怎么办？",
            
            # 人身安全相关
            "怎么教孩子防范陌生人？",
            "如何教孩子保护自己？",
            "孩子独自在家安全吗？",
            "怎么给孩子进行安全教育？",
            "孩子走失了怎么办？"
        ]
        
        return [{'text': sample, 'intent': 'safety_prevention', 'intent_code': 1004, 'age_group': 'all'} 
                for sample in samples]
    
    def _generate_learning_education_data(self) -> List[Dict]:
        """生成学习教育相关训练数据"""
        samples = [
            # 学习兴趣相关
            "孩子不爱学习怎么办？",
            "如何培养孩子的学习兴趣？",
            "宝宝对什么都不感兴趣怎么办？",
            "孩子学习没有动力，怎么激发？",
            "如何让孩子主动学习？",
            
            # 具体学科相关
            "如何培养孩子的阅读兴趣？",
            "孩子数学成绩不好，怎么提高？",
            "宝宝语言发育慢，怎么训练？",
            "孩子写字很难看，需要练习吗？",
            "如何提高孩子的表达能力？",
            
            # 兴趣培养相关
            "怎么选择适合孩子的兴趣班？",
            "孩子学钢琴没兴趣，要坚持吗？",
            "宝宝几岁开始学画画比较好？",
            "如何发现孩子的天赋？",
            "孩子兴趣太多，怎么选择？",
            
            # 学校适应相关
            "孩子不适应新学校怎么办？",
            "宝宝不愿意上幼儿园，怎么引导？",
            "孩子在学校被欺负了怎么办？",
            "如何帮助孩子适应集体生活？",
            "孩子害怕老师怎么办？"
        ]
        
        return [{'text': sample, 'intent': 'learning_education', 'intent_code': 1005, 'age_group': '6-12'} 
                for sample in samples]
    
    def _generate_sleep_habits_data(self) -> List[Dict]:
        """生成睡眠习惯相关训练数据"""
        samples = [
            # 睡眠问题相关
            "宝宝晚上不睡觉怎么办？",
            "孩子入睡困难，总是翻来覆去？",
            "宝宝半夜总是醒来哭闹？",
            "孩子睡眠质量不好怎么改善？",
            "宝宝白天睡太多，晚上不睡？",
            
            # 睡眠习惯相关
            "怎么建立良好的睡眠习惯？",
            "孩子几点睡觉比较合适？",
            "宝宝需要睡多长时间？",
            "如何培养孩子独立睡觉？",
            "孩子总是要人陪着睡怎么办？",
            
            # 睡眠环境相关
            "宝宝睡觉环境怎么布置？",
            "孩子睡觉要不要开夜灯？",
            "宝宝和父母一起睡好吗？",
            "孩子睡觉踢被子怎么办？",
            "宝宝睡觉房间温度多少合适？",
            
            # 睡眠异常相关
            "孩子总是做噩梦，怎么缓解？",
            "宝宝睡觉打鼾正常吗？",
            "孩子睡觉磨牙是什么原因？",
            "宝宝睡觉出汗多正常吗？",
            "孩子有梦游现象怎么办？"
        ]
        
        return [{'text': sample, 'intent': 'sleep_habits', 'intent_code': 1006, 'age_group': 'all'} 
                for sample in samples]
    
    def _generate_social_skills_data(self) -> List[Dict]:
        """生成社交技能相关训练数据"""
        samples = [
            # 分享合作相关
            "孩子不会分享玩具怎么办？",
            "宝宝很自私不愿意分享？",
            "如何教孩子学会合作？",
            "孩子总是抢别人的东西？",
            "宝宝不懂得轮流等待怎么办？",
            
            # 交友相关
            "怎么教孩子与人交往？",
            "孩子在学校没有朋友，怎么帮助他？",
            "宝宝害怕和其他小朋友玩？",
            "孩子交朋友总是被拒绝？",
            "如何提高孩子的社交能力？",
            
            # 礼貌礼仪相关
            "如何教孩子懂礼貌？",
            "宝宝见人不打招呼怎么办？",
            "孩子说话很粗鲁，怎么纠正？",
            "如何培养孩子的礼仪习惯？",
            "宝宝在公共场所大声喧哗？",
            
            # 团队协作相关
            "如何培养孩子的团队合作能力？",
            "孩子不愿意参加集体活动？",
            "宝宝在团队中总是被忽视？",
            "如何提高孩子的领导力？",
            "孩子在集体中很被动怎么办？"
        ]
        
        return [{'text': sample, 'intent': 'social_skills', 'intent_code': 1007, 'age_group': '6-12'} 
                for sample in samples]
    
    def _generate_puberty_changes_data(self) -> List[Dict]:
        """生成青春期变化相关训练数据"""
        samples = [
            # 叛逆行为相关
            "孩子进入青春期很叛逆怎么办？",
            "青春期孩子不听话，总是顶嘴？",
            "孩子变得很冷漠，不愿意沟通？",
            "青春期孩子情绪波动很大？",
            "孩子开始有自己的秘密，正常吗？",
            
            # 身体变化相关
            "女儿来月经了，需要注意什么？",
            "儿子开始变声了，这正常吗？",
            "孩子青春期长痘痘怎么办？",
            "青春期孩子体味重怎么办？",
            "孩子身体发育和同龄人不同步？",
            
            # 心理变化相关
            "如何与青春期的孩子沟通？",
            "孩子开始关注异性，怎么引导？",
            "青春期孩子自尊心很强？",
            "孩子对未来很迷茫怎么办？",
            "青春期孩子压力大，怎么缓解？",
            
            # 性教育相关
            "怎么给孩子进行性教育？",
            "孩子问性相关问题怎么回答？",
            "如何预防青春期孩子早恋？",
            "孩子对性好奇，怎么正确引导？",
            "青春期性教育什么时候开始？"
        ]
        
        return [{'text': sample, 'intent': 'puberty_changes', 'intent_code': 1008, 'age_group': '12-18'} 
                for sample in samples]
    
    def _generate_parent_guidance_data(self) -> List[Dict]:
        """生成家长指导相关训练数据"""
        samples = [
            # 亲子关系相关
            "怎么建立良好的亲子关系？",
            "孩子和我不亲近怎么办？",
            "如何增进与孩子的感情？",
            "孩子总是和我对着干？",
            "怎么让孩子信任我？",
            
            # 教育方法相关
            "孩子犯错了应该怎么教育？",
            "如何正确地批评孩子？",
            "孩子不听话可以打吗？",
            "怎么给孩子设立规矩？",
            "如何平衡严格和宽松？",
            
            # 鼓励支持相关
            "如何鼓励孩子建立自信？",
            "孩子失败了怎么安慰？",
            "如何表扬孩子才有效？",
            "怎么支持孩子的兴趣爱好？",
            "孩子遇到挫折怎么引导？",
            
            # 时间管理相关
            "如何平衡工作和陪伴孩子？",
            "工作忙没时间陪孩子怎么办？",
            "怎么提高陪伴孩子的质量？",
            "孩子总是要求陪伴怎么办？",
            "如何安排亲子时间？"
        ]
        
        return [{'text': sample, 'intent': 'parent_guidance', 'intent_code': 1009, 'age_group': 'all'} 
                for sample in samples]
    
    def _generate_emergency_data(self) -> List[Dict]:
        """生成紧急情况相关训练数据"""
        samples = [
            # 发热相关
            "孩子发高烧39度怎么办？",
            "宝宝突然发烧了，很急！",
            "孩子发烧抽搐了怎么办？",
            "宝宝发烧不退，需要去医院吗？",
            "孩子高热惊厥怎么处理？",
            
            # 呼吸问题相关
            "宝宝呼吸困难，很急！",
            "孩子哮喘发作了怎么办？",
            "宝宝咳嗽得很厉害，喘不过气？",
            "孩子被东西卡住喉咙了！",
            "宝宝呼吸急促，脸色发紫？",
            
            # 外伤相关
            "孩子摔倒头部出血了！",
            "宝宝被烫伤了，怎么处理？",
            "孩子手指被夹伤了，很严重！",
            "宝宝从高处摔下来了！",
            "孩子被动物咬伤了怎么办？",
            
            # 中毒相关
            "宝宝误食了药片，怎么办？",
            "孩子喝了清洁剂，很危险！",
            "宝宝吃了有毒的东西！",
            "孩子误食了大量维生素？",
            "宝宝中毒了，症状很严重！",
            
            # 过敏反应相关
            "孩子过敏反应很严重！",
            "宝宝全身起疹子，很痒！",
            "孩子食物过敏，脸肿了！",
            "宝宝过敏性休克怎么办？",
            "孩子药物过敏，很严重！"
        ]
        
        return [{'text': sample, 'intent': 'emergency_child', 'intent_code': 1010, 'age_group': 'all'} 
                for sample in samples]
    
    def save_dataset(self, dataset: List[Dict], filepath: str):
        """
        保存训练数据集到文件
        
        Args:
            dataset: 训练数据集
            filepath: 文件路径
        """
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            
            # 添加元数据
            data_with_metadata = {
                'metadata': {
                    'created_at': datetime.now().isoformat(),
                    'total_samples': len(dataset),
                    'intents': list(set(item['intent'] for item in dataset)),
                    'description': '儿童健康意图识别训练数据集'
                },
                'data': dataset
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data_with_metadata, f, ensure_ascii=False, indent=2)
                
            print(f"训练数据集已保存到: {filepath}")
            print(f"总样本数: {len(dataset)}")
            
        except Exception as e:
            print(f"保存训练数据集失败: {e}")
    
    def load_dataset(self, filepath: str) -> List[Dict]:
        """
        从文件加载训练数据集
        
        Args:
            filepath: 文件路径
            
        Returns:
            list: 训练数据集
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            if isinstance(data, dict) and 'data' in data:
                return data['data']
            else:
                return data
                
        except Exception as e:
            print(f"加载训练数据集失败: {e}")
            return []


if __name__ == "__main__":
    # 生成训练数据集
    generator = ChildHealthTrainingDataGenerator()
    dataset = generator.generate_comprehensive_dataset()
    
    # 保存到文件
    generator.save_dataset(dataset, 'app/data/child_health_training_dataset.json')