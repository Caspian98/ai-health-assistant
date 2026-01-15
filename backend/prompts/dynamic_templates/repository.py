import os
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

class TemplateRepository:
    """管理模板的存储和检索"""
    
    def __init__(self, templates_dir: str, dynamic_templates_dir: str):
        self.templates_dir = templates_dir
        self.dynamic_templates_dir = dynamic_templates_dir
        
        # 确保目录存在
        os.makedirs(self.templates_dir, exist_ok=True)
        os.makedirs(self.dynamic_templates_dir, exist_ok=True)
        
        self.logger = logging.getLogger(__name__)
    
    def load_preset_templates(self) -> Dict[str, Dict]:
        """加载所有预设模板"""
        templates = {}
        
        try:
            # 遍历模板目录
            for filename in os.listdir(self.templates_dir):
                if filename.endswith('.json'):
                    file_path = os.path.join(self.templates_dir, filename)
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            template = json.load(f)
                            template_id = filename[:-5]  # 移除.json后缀
                            templates[template_id] = template
                    except Exception as e:
                        self.logger.error(f"加载模板 {filename} 失败: {str(e)}")
        except Exception as e:
            self.logger.error(f"加载预设模板目录失败: {str(e)}")
        
        return templates
    
    def load_dynamic_templates(self) -> Dict[str, Dict]:
        """加载所有动态生成的模板"""
        templates = {}
        
        try:
            # 遍历动态模板目录
            for filename in os.listdir(self.dynamic_templates_dir):
                if filename.endswith('.json'):
                    file_path = os.path.join(self.dynamic_templates_dir, filename)
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            template = json.load(f)
                            template_id = filename[:-5]  # 移除.json后缀
                            templates[template_id] = template
                    except Exception as e:
                        self.logger.error(f"加载动态模板 {filename} 失败: {str(e)}")
        except Exception as e:
            self.logger.error(f"加载动态模板目录失败: {str(e)}")
        
        return templates
    
    def save_dynamic_template(self, template_id: str, template: Dict) -> bool:
        """保存动态生成的模板"""
        try:
            file_path = os.path.join(self.dynamic_templates_dir, f"{template_id}.json")
            
            # 添加版本控制元数据
            if 'metadata' not in template:
                template['metadata'] = {}
            
            if 'version' not in template['metadata']:
                template['metadata']['version'] = '1.0'
            
            template['metadata']['last_updated'] = datetime.now().isoformat()
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(template, f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"成功保存动态模板: {template_id}")
            return True
        except Exception as e:
            self.logger.error(f"保存动态模板 {template_id} 失败: {str(e)}")
            return False
    
    def get_template(self, template_id: str) -> Optional[Dict]:
        """获取指定ID的模板"""
        # 首先检查预设模板
        preset_path = os.path.join(self.templates_dir, f"{template_id}.json")
        if os.path.exists(preset_path):
            try:
                with open(preset_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.error(f"读取预设模板 {template_id} 失败: {str(e)}")
        
        # 然后检查动态模板
        dynamic_path = os.path.join(self.dynamic_templates_dir, f"{template_id}.json")
        if os.path.exists(dynamic_path):
            try:
                with open(dynamic_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.error(f"读取动态模板 {template_id} 失败: {str(e)}")
        
        return None
    
    def delete_template(self, template_id: str) -> bool:
        """删除指定ID的模板"""
        # 只允许删除动态模板
        dynamic_path = os.path.join(self.dynamic_templates_dir, f"{template_id}.json")
        if os.path.exists(dynamic_path):
            try:
                os.remove(dynamic_path)
                self.logger.info(f"成功删除动态模板: {template_id}")
                return True
            except Exception as e:
                self.logger.error(f"删除动态模板 {template_id} 失败: {str(e)}")
        
        return False
    
    def update_template(self, template_id: str, template: Dict) -> bool:
        """更新指定ID的模板"""
        # 检查模板是否存在
        existing_template = self.get_template(template_id)
        if not existing_template:
            self.logger.warning(f"模板 {template_id} 不存在，无法更新")
            return False
        
        # 更新版本信息
        if 'metadata' in existing_template and 'version' in existing_template['metadata']:
            try:
                current_version = existing_template['metadata']['version']
                version_parts = current_version.split('.')
                minor_version = int(version_parts[1]) + 1
                new_version = f"{version_parts[0]}.{minor_version}"
                
                if 'metadata' not in template:
                    template['metadata'] = {}
                
                template['metadata']['version'] = new_version
                template['metadata']['previous_version'] = current_version
            except Exception as e:
                self.logger.warning(f"更新版本信息失败: {str(e)}")
        
        # 保存更新后的模板
        return self.save_dynamic_template(template_id, template)