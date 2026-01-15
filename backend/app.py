from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
from dotenv import load_dotenv
import sqlite3
from datetime import datetime
import json
# 在导入部分添加
from together import Together
import openai
from PIL import Image
import pytesseract
from PyPDF2 import PdfReader
# 添加pdf2image库
from pdf2image import convert_from_path
import tempfile

# 添加意图识别和提示词管理相关导入
from intent_recognition import IntentRecognizer
from enhanced_intent_model import EnhancedIntentRecognizer
from prompts.prompt_manager import PromptManager

# 加载环境变量
load_dotenv()

app = Flask(__name__)
# 更精确的CORS配置
CORS(app, resources={
    r"/api/*": {
        "origins": ["*"],  # 允许所有来源，仅用于开发环境
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# 配置
app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_FILE_SIZE', 16777216))
app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', 'uploads')
ALLOWED_EXTENSIONS = set(os.getenv('ALLOWED_EXTENSIONS', 'pdf,jpg,jpeg,png').split(','))

# OpenAI配置
openai.api_key = os.getenv('OPENAI_API_KEY')

# 替换为
import google.generativeai as genai
genai.configure(api_key=os.getenv('GOOGLE_API_KEY'))

# 添加Together API配置
together_client = Together(api_key=os.getenv('TOGETHER_API_KEY'))

# 确保上传目录存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_image(image_path):
    try:
        # 打开图片
        image = Image.open(image_path)
        print(f"图片已成功打开，尺寸: {image.size}, 格式: {image.format}")
        
        # 图片预处理
        # 转换为灰度图
        gray_image = image.convert('L')
        # 二值化处理
        threshold = 150
        binary_image = gray_image.point(lambda x: 0 if x < threshold else 255, '1')
        
        # 使用多种语言配置尝试OCR
        text_results = []
        
        # 尝试中文+英文
        text_chi_eng = pytesseract.image_to_string(image, lang='chi_sim+eng')
        if text_chi_eng.strip():
            text_results.append(text_chi_eng)
        
        # 尝试仅中文
        text_chi = pytesseract.image_to_string(image, lang='chi_sim')
        if text_chi.strip() and text_chi != text_chi_eng:
            text_results.append(text_chi)
            
        # 尝试预处理后的图片
        text_preprocessed = pytesseract.image_to_string(binary_image, lang='chi_sim+eng')
        if text_preprocessed.strip() and text_preprocessed not in text_results:
            text_results.append(text_preprocessed)
        
        # 选择最长的结果作为最终结果
        if text_results:
            final_text = max(text_results, key=len)
            print(f"成功提取文本，长度: {len(final_text)}")
            
            # 解析提取的文本为结构化数据
            structured_data = parse_health_report(final_text)
            return structured_data
        else:
            print("未能从图片中提取到文本")
            return {"error": "未能从图片中提取到文本"}
    except Exception as e:
        print(f"提取文本时出错: {str(e)}")
        return {"error": f"提取文本时出错: {str(e)}"}

def extract_text_from_pdf(pdf_path):
    """从PDF中提取文字，支持OCR处理，增强质量验证"""
    try:
        print(f"正在处理PDF: {pdf_path}")
        reader = PdfReader(pdf_path)
        print(f"PDF已成功打开，页数: {len(reader.pages)}")
        
        all_page_texts = []
        extraction_method = "direct"  # 记录提取方法
        
        # 尝试直接提取文本
        for i, page in enumerate(reader.pages):
            try:
                page_text = page.extract_text()
                if page_text.strip():
                    all_page_texts.append({
                        "page": i + 1,
                        "text": page_text,
                        "method": "direct"
                    })
                    print(f"第{i+1}页直接提取文本长度: {len(page_text)}")
            except Exception as page_error:
                print(f"处理第{i+1}页时出错: {str(page_error)}")
        
        # 如果直接提取效果不好，尝试OCR
        if not all_page_texts or sum(len(p["text"]) for p in all_page_texts) < 100:
            print("PDF文件文本提取效果不佳，尝试OCR处理")
            extraction_method = "ocr"
            all_page_texts = []
            
            with tempfile.TemporaryDirectory() as path:
                images = convert_from_path(pdf_path, output_folder=path, dpi=300)  # 提高DPI
                
                for i, image in enumerate(images):
                    print(f"正在对第{i+1}页进行OCR处理")
                    
                    # 改进的OCR处理
                    ocr_result = perform_enhanced_ocr(image)
                    if ocr_result["text"].strip():
                        all_page_texts.append({
                            "page": i + 1,
                            "text": ocr_result["text"],
                            "method": "ocr",
                            "confidence": ocr_result["confidence"]
                        })
        
        if not all_page_texts:
            return {"error": "PDF文件未包含可提取的文本内容"}
        
        # 合并文本并保留页面信息
        combined_text = "\n\n--- 页面分隔 ---\n\n".join([p["text"] for p in all_page_texts])
        
        print(f"总提取的文本长度: {len(combined_text)}")
        print(f"提取方法: {extraction_method}")
        
        # 增强的文本解析
        structured_data = parse_health_report_enhanced(combined_text, {
            "pages": all_page_texts,
            "extraction_method": extraction_method,
            "source_type": "pdf"
        })
        
        return structured_data
        
    except Exception as e:
        print(f"PDF文字提取错误: {str(e)}")
        return {"error": f"PDF文字提取失败: {str(e)}"}

def perform_enhanced_ocr(image):
    """增强的OCR处理，包含质量评估"""
    # 图片预处理
    gray_image = image.convert('L')
    
    # 多种预处理方法
    preprocessing_methods = [
        lambda img: img,  # 原图
        lambda img: img.point(lambda x: 0 if x < 150 else 255, '1'),  # 二值化
        lambda img: img.point(lambda x: 0 if x < 120 else 255, '1'),  # 更强二值化
    ]
    
    best_result = {"text": "", "confidence": 0}
    
    for method in preprocessing_methods:
        processed_img = method(gray_image)
        
        # 尝试不同语言配置
        for lang in ['chi_sim+eng', 'chi_sim', 'eng']:
            try:
                # 获取详细OCR结果
                data = pytesseract.image_to_data(processed_img, lang=lang, output_type=pytesseract.Output.DICT)
                
                # 计算平均置信度
                confidences = [int(conf) for conf in data['conf'] if int(conf) > 0]
                avg_confidence = sum(confidences) / len(confidences) if confidences else 0
                
                # 提取文本
                text = pytesseract.image_to_string(processed_img, lang=lang)
                
                if avg_confidence > best_result["confidence"] and text.strip():
                    best_result = {
                        "text": text,
                        "confidence": avg_confidence
                    }
            except Exception as e:
                continue
    
    return best_result

def parse_health_report(text):
    """将OCR提取的文本解析为结构化数据"""
    lines = text.strip().split('\n')
    
    # 初始化结构化数据
    structured_data = {
        "report_type": "",
        "metadata": {},
        "indicators": [],
        "raw_text": text  # 保留原始文本用于验证
    }
    
    # 扩展报告类型识别
    report_types = {
        "血常规": ["血常规", "血细胞", "白细胞", "红细胞", "血红蛋白", "血小板"],
        "生化": ["生化", "肝功能", "肾功能", "血脂", "血糖", "总胆固醇", "甘油三酯"],
        "尿常规": ["尿常规", "尿液", "尿蛋白", "尿糖"],
        "眼科": ["眼科", "裸视力", "矫正视力", "色觉", "外眼", "眼科其它", "裂隙灯检查", "眼底镜检查"],
        "心电图": ["心电图", "ECG", "心律", "心率"],
        "B超": ["B超", "超声", "彩超"],
        "X光": ["X光", "胸片", "DR"]
    }
    
    # 识别报告类型
    for report_type, keywords in report_types.items():
        if any(keyword in text for keyword in keywords):
            structured_data["report_type"] = report_type
            break
    
    # 如果没有识别出特定类型，尝试通用识别
    if not structured_data["report_type"]:
        if any(keyword in text for keyword in ["检验", "检查", "报告"]):
            structured_data["report_type"] = "通用检查报告"
        else:
            structured_data["report_type"] = "未知类型"
    
    # 提取元数据
    metadata_keywords = ["检查者", "操作者", "审核者", "检验日期", "报告日期", "样本号", "姓名", "性别", "年龄"]
    for line in lines:
        for keyword in metadata_keywords:
            if keyword in line:
                parts = line.split(keyword)
                if len(parts) > 1:
                    structured_data["metadata"][keyword] = parts[1].strip()
    
    # 根据报告类型采用不同的解析策略
    if structured_data["report_type"] == "眼科":
        # 眼科报告特殊处理
        structured_data["indicators"] = parse_eye_report(lines)
    else:
        # 通用数值型指标解析
        structured_data["indicators"] = parse_numeric_indicators(lines)
    
    return structured_data

def parse_eye_report(lines):
    """专门解析眼科报告"""
    indicators = []
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # 眼科常见项目模式
        eye_patterns = [
            (r'裸视力\s*\(([^)]+)\)\s*([\d\.]+)', '裸视力'),
            (r'矫正视力\s*\(([^)]+)\)\s*([\d\.]*)', '矫正视力'),
            (r'色觉\s*([^\s]+)', '色觉'),
            (r'外眼\s*([^\s]+)', '外眼'),
            (r'眼科其[它他]\s*([^\s]+)', '眼科其它'),
            (r'裂隙灯检查\s*([^\s]+)', '裂隙灯检查'),
            (r'眼底镜检查\s*([^\s]+)', '眼底镜检查')
        ]
        
        for pattern, name in eye_patterns:
            import re
            match = re.search(pattern, line)
            if match:
                if len(match.groups()) >= 2:
                    # 有眼别和数值
                    eye_side = match.group(1)
                    value = match.group(2)
                    indicator = {
                        "name": f"{name}({eye_side})",
                        "value": value,
                        "unit": "",
                        "reference_range": "",
                        "code": ""
                    }
                else:
                    # 只有结果
                    value = match.group(1)
                    indicator = {
                        "name": name,
                        "value": value,
                        "unit": "",
                        "reference_range": "",
                        "code": ""
                    }
                indicators.append(indicator)
                break
    
    return indicators

def parse_numeric_indicators(lines):
    """解析数值型指标（原有逻辑）"""
    indicators = []
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        parts = line.split()
        
        if len(parts) >= 2 and any(is_numeric(part) for part in parts):
            name_parts = []
            value = None
            unit = ""
            reference_range = ""
            code = ""
            
            name_parts.append(parts[0])
            
            if len(parts) > 1 and parts[1].isupper() and len(parts[1]) <= 5:
                code = parts[1]
            elif len(parts) > 1:
                name_parts.append(parts[1])
            
            for j, part in enumerate(parts):
                if is_numeric(part) and not value:
                    value = part
                    if j+1 < len(parts) and not is_numeric(parts[j+1]):
                        unit = parts[j+1]
                elif "-" in part and not reference_range:
                    reference_range = part
            
            if value:
                indicator = {
                    "name": " ".join(name_parts),
                    "code": code,
                    "value": value,
                    "reference_range": reference_range,
                    "unit": unit
                }
                indicators.append(indicator)
    
    return indicators

def is_numeric(text):
    """检查文本是否为数字（包括小数）"""
    try:
        float(text)
        return True
    except (ValueError, TypeError):
        return False

def parse_health_report_enhanced(text, metadata=None):
    """增强的健康报告解析，支持多种报告类型和质量验证"""
    lines = text.strip().split('\n')
    
    structured_data = {
        "report_type": "",
        "metadata": metadata or {},
        "indicators": [],
        "raw_text": text,
        "parsing_quality": "unknown"
    }
    
    # 扩展的报告类型识别
    report_types = {
        "血常规": ["血常规", "血细胞", "白细胞", "红细胞", "血红蛋白", "血小板", "WBC", "RBC", "HGB", "PLT"],
        "生化全套": ["生化", "肝功能", "肾功能", "血脂", "血糖", "总胆固醇", "甘油三酯", "ALT", "AST", "CREA", "BUN"],
        "尿常规": ["尿常规", "尿液", "尿蛋白", "尿糖", "尿胆原", "亚硝酸盐"],
        "眼科检查": ["眼科", "裸视力", "矫正视力", "色觉", "外眼", "眼科其它", "裂隙灯", "眼底"],
        "心电图": ["心电图", "ECG", "心律", "心率", "窦性"],
        "超声检查": ["B超", "超声", "彩超", "多普勒"],
        "影像检查": ["X光", "胸片", "DR", "CT", "MRI"],
        "体格检查": ["身高", "体重", "血压", "脉搏", "体温", "BMI"]
    }
    
    # 识别报告类型（支持多类型）
    detected_types = []
    for report_type, keywords in report_types.items():
        if any(keyword in text for keyword in keywords):
            detected_types.append(report_type)
    
    if detected_types:
        structured_data["report_type"] = ", ".join(detected_types)
    else:
        structured_data["report_type"] = "综合体检报告"
    
    # 根据检测到的类型选择解析策略
    if "眼科检查" in detected_types:
        eye_indicators = parse_eye_report(lines)
        structured_data["indicators"].extend(eye_indicators)
    
    if any(t in detected_types for t in ["血常规", "生化全套", "尿常规"]):
        numeric_indicators = parse_numeric_indicators(lines)
        structured_data["indicators"].extend(numeric_indicators)
    
    if "体格检查" in detected_types:
        physical_indicators = parse_physical_exam(lines)
        structured_data["indicators"].extend(physical_indicators)
    
    # 如果没有特定类型，使用通用解析
    if not structured_data["indicators"]:
        structured_data["indicators"] = parse_generic_report(lines)
    
    # 评估解析质量
    structured_data["parsing_quality"] = assess_parsing_quality(structured_data, text)
    
    return structured_data

def parse_physical_exam(lines):
    """解析体格检查数据"""
    indicators = []
    
    physical_patterns = [
        (r'身高[：:]*\s*([\d\.]+)\s*cm', '身高', 'cm'),
        (r'体重[：:]*\s*([\d\.]+)\s*kg', '体重', 'kg'),
        (r'血压[：:]*\s*([\d/]+)\s*mmHg', '血压', 'mmHg'),
        (r'脉搏[：:]*\s*([\d]+)\s*次/分', '脉搏', '次/分'),
        (r'体温[：:]*\s*([\d\.]+)\s*℃', '体温', '℃'),
        (r'BMI[：:]*\s*([\d\.]+)', 'BMI', 'kg/m²')
    ]
    
    for line in lines:
        for pattern, name, unit in physical_patterns:
            import re
            match = re.search(pattern, line)
            if match:
                indicators.append({
                    "name": name,
                    "value": match.group(1),
                    "unit": unit,
                    "reference_range": "",
                    "code": ""
                })
                break
    
    return indicators

def parse_generic_report(lines):
    """通用报告解析"""
    indicators = []
    
    for line in lines:
        line = line.strip()
        if not line or len(line) < 3:
            continue
        
        # 寻找包含冒号的行，可能是指标
        if '：' in line or ':' in line:
            parts = re.split('[：:]', line, 1)
            if len(parts) == 2:
                name = parts[0].strip()
                value = parts[1].strip()
                
                if name and value:
                    indicators.append({
                        "name": name,
                        "value": value,
                        "unit": "",
                        "reference_range": "",
                        "code": ""
                    })
    
    return indicators

def assess_parsing_quality(structured_data, original_text):
    """评估解析质量"""
    indicators_count = len(structured_data["indicators"])
    text_length = len(original_text)
    
    if indicators_count == 0:
        return "poor"
    elif indicators_count < 3 and text_length > 500:
        return "low"
    elif indicators_count >= 3 and text_length > 200:
        return "good"
    else:
        return "medium"
def analyze_health_report(structured_data):
    try:
        # 提取结构化数据
        report_type = structured_data.get('report_type', '健康报告')
        indicators = structured_data.get('indicators', [])
        metadata = structured_data.get('metadata', {})
        
        # 构建指标描述
        indicators_text = ""
        if indicators:
            indicators_text = "\n检测指标：\n"
            for indicator in indicators:
                name = indicator.get('name', '')
                value = indicator.get('value', '')
                unit = indicator.get('unit', '')
                reference_range = indicator.get('reference_range', '')
                
                if name and value:
                    indicators_text += f"- {name}: {value}"
                    if unit:
                        indicators_text += f" {unit}"
                    if reference_range:
                        indicators_text += f" (参考范围: {reference_range})"
                    indicators_text += "\n"
        
        # 构建元数据描述
        metadata_text = ""
        if metadata:
            metadata_text = "\n报告信息：\n"
            for key, value in metadata.items():
                if value:
                    metadata_text += f"- {key}: {value}\n"
        
        # 使用 PromptManager 获取体检报告分析模板
        template = prompt_manager.get_template_by_id('health_report_analysis')
        if not template:
            print("未找到体检报告分析模板，使用默认模板")
            template = {
                'system': "你是一个专业的医疗健康顾问，能够分析体检报告并提供健康建议。请用中文回答，语言要通俗易懂。",
                'template': "请作为专业的医疗健康顾问，分析以下{{report_type}}：\n\n{{metadata_text}}\n{{indicators_text}}\n\n请提供：\n1. 整体健康状况评估\n2. 异常指标分析（如有）\n3. 健康建议\n4. 注意事项\n\n请用通俗易懂的语言解释，避免过于专业的医学术语。同时请注意，这只是健康参考，不能替代专业医疗诊断。"
            }
        
        # 填充模板
        context = {
            'report_type': report_type,
            'metadata_text': metadata_text,
            'indicators_text': indicators_text
        }
        prompt_content = prompt_manager.fill_template(template, context)
        system_prompt = prompt_manager.get_system_prompt(template)
        
        print(f"构建的AI提示: {prompt_content[:200]}...")
        
        # 调用Together AI进行分析
        response = together_client.chat.completions.create(
            model="meta-llama/Llama-3.2-11B-Vision-Instruct-Turbo",
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": prompt_content
                }
            ],
            max_tokens=1000,
            temperature=0.7
        )
        
        analysis_text = response.choices[0].message.content
        print(f"AI分析结果: {analysis_text[:100]}...")
        
        return {
            "structured_data": structured_data,
            "analysis": analysis_text,
            "prompt": prompt_content
        }
        
    except Exception as e:
        print(f"AI分析过程中出错: {str(e)}")
        return {
            "structured_data": structured_data,
            "analysis": f"分析过程中出现错误: {str(e)}",
            "prompt": "分析失败"
        }

@app.route('/')
def index():
    return jsonify({
        'message': 'AI健康助手API服务',
        'version': '1.0.0',
        'status': 'running',
        'endpoints': {
            'upload': '/api/upload',
            'analyze': '/api/analyze',
            'health': '/api/health'
        }
    })

@app.route('/api/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/upload', methods=['POST'])
def upload_file():
    try:
        if 'file' not in request.files:
            return jsonify({'error': '没有选择文件'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': '没有选择文件'}), 400
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
            filename = timestamp + filename
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # 提取文件内容
            file_extension = filename.rsplit('.', 1)[1].lower()
            
            if file_extension == 'pdf':
                extracted_data = extract_text_from_pdf(filepath)
                # 检查是否返回了错误信息
                if isinstance(extracted_data, dict) and "error" in extracted_data:
                    return jsonify({
                        'error': extracted_data["error"],
                        'analysis': {
                            'structured_data': {},
                            'prompt': "无法解析PDF内容"
                        }
                    }), 400
                    
                # 如果是结构化数据，直接进行分析
                print(f"PDF文本提取完成，已转换为结构化数据")
                print("开始AI分析...")
                analysis_result = analyze_health_report(extracted_data)
                print("AI分析完成")
                
                return jsonify({
                    'analysis': analysis_result,
                    'filename': filename,
                    'timestamp': datetime.now().isoformat()
                })
                
            elif file_extension in ['jpg', 'jpeg', 'png']:
                extracted_data = extract_text_from_image(filepath)
                if isinstance(extracted_data, dict) and "error" not in extracted_data:
                    # 如果是结构化数据，直接进行分析
                    print(f"图片文本提取完成，已转换为结构化数据")
                    print("开始AI分析...")
                    analysis_result = analyze_health_report(extracted_data)
                    print("AI分析完成")
                    
                    return jsonify({
                        'analysis': analysis_result,
                        'filename': filename,
                        'timestamp': datetime.now().isoformat()
                    })
                else:
                    # 如果提取失败，返回错误
                    error_msg = extracted_data.get("error", "图片文本提取失败") if isinstance(extracted_data, dict) else "图片文本提取失败"
                    print(f"错误: {error_msg}")
                    return jsonify({'error': error_msg}), 400
            else:
                print(f"错误: 不支持的文件格式 {file_extension}")
                return jsonify({'error': '不支持的文件格式'}), 400
        else:
            return jsonify({'error': '不支持的文件格式'}), 400
    except Exception as e:
        print(f"分析报告时出错: {str(e)}")
        return jsonify({'error': f'分析报告时出错: {str(e)}'}), 500

@app.route('/api/files/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': '文件太大，请选择小于16MB的文件'}), 413

# 移除重复的错误处理器，统一错误处理
@app.errorhandler(500)
def internal_error(e):
    app.logger.error(f'Server Error: {e}')
    return jsonify({'error': '服务器内部错误', 'code': 500}), 500

@app.errorhandler(404)
def not_found(e):
    app.logger.warning(f'Not Found: {e}')
    return jsonify({'error': '资源未找到', 'code': 404}), 404

@app.route('/api/analyze', methods=['POST', 'OPTIONS'])
def analyze_file():
    # 处理OPTIONS请求（CORS预检请求）
    if request.method == 'OPTIONS':
        return '', 200
        
    try:
        data = request.get_json()
        if not data or 'filename' not in data:
            return jsonify({'error': '缺少文件名参数'}), 400
            
        filename = data['filename']
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        if not os.path.exists(filepath):
            return jsonify({'error': '文件不存在'}), 404
            
        # 提取文件内容
        file_extension = filename.rsplit('.', 1)[1].lower()
        
        if file_extension == 'pdf':
            extracted_data = extract_text_from_pdf(filepath)
        elif file_extension in ['jpg', 'jpeg', 'png']:
            extracted_data = extract_text_from_image(filepath)
        else:
            return jsonify({'error': '不支持的文件格式'}), 400
            
        # 检查是否返回了错误信息
        if isinstance(extracted_data, dict) and "error" in extracted_data:
            return jsonify({
                'error': extracted_data["error"],
                'analysis': {
                    'structured_data': {},
                    'prompt': "无法解析文件内容"
                }
            }), 400
            
        # 分析数据
        print(f"文件内容提取完成，已转换为结构化数据")
        print("开始AI分析...")
        analysis_result = analyze_health_report(extracted_data)
        print("AI分析完成")
        
        return jsonify({
            'analysis': analysis_result,
            'filename': filename,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        print(f"分析文件时出错: {str(e)}")
        return jsonify({'error': f'分析文件时出错: {str(e)}'}), 500

# 初始化意图识别和提示管理组件
try:
    # 优先使用增强版意图识别模型
    intent_recognizer = EnhancedIntentRecognizer()
    print("已加载增强版意图识别模型")
except Exception as e:
    try:
        # 降级到基础版本
        intent_recognizer = IntentRecognizer()
        print("已加载基础版意图识别模型")
    except Exception as e2:
        print(f"意图识别模型加载失败: {e2}")
        intent_recognizer = None

try:
    prompt_manager = PromptManager()
    print("已加载提示词管理器")
except Exception as e:
    print(f"提示词管理器加载失败: {e}")
    prompt_manager = None

# 添加关键词推断函数
def infer_intent_from_keywords(message):
    """基于关键词推断意图"""
    message_lower = message.lower()
    
    # 健康咨询关键词
    if any(keyword in message_lower for keyword in ['血脂', '血压', '血糖', '胆固醇', '症状', '疼痛', '不适']):
        return {
            'code': 'health_consultation',
            'confidence': 0.8,
            'intent_code': 101,
            'intent_name': 'health_consultation'
        }
    
    # 饮食建议关键词
    elif any(keyword in message_lower for keyword in ['饮食', '吃什么', '食物', '营养']):
        return {
            'code': 'advice_diet',
            'confidence': 0.7,
            'intent_code': 202,
            'intent_name': 'advice_diet'
        }
    
    # 运动建议关键词
    elif any(keyword in message_lower for keyword in ['运动', '锻炼', '健身']):
        return {
            'code': 'advice_exercise',
            'confidence': 0.7,
            'intent_code': 203,
            'intent_name': 'advice_exercise'
        }
    
    # 默认返回健康咨询
    else:
        return {
            'code': 'health_consultation',
            'confidence': 0.5,
            'intent_code': 101,
            'intent_name': 'health_consultation'
        }

@app.route('/api/chat', methods=['POST', 'OPTIONS'])
def chat():
    """处理聊天消息，集成意图识别和动态提示词系统"""
    if request.method == 'OPTIONS':
        return '', 200
    
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({
                'code': 400,
                'error': '请提供消息内容'
            }), 400
        
        user_message = data['message'].strip()
        if not user_message:
            return jsonify({
                'code': 400,
                'error': '消息不能为空'
            }), 400
        
        print(f"收到用户消息: {user_message}")
        
        # 1. 意图识别
        intent_result = None
        if intent_recognizer:
            try:
                intent_prediction = intent_recognizer.predict(user_message, threshold=0.3)
                print(f"意图识别结果: {intent_prediction}")
                if isinstance(intent_prediction.get('intent'), str):
                    intent_code = hash(intent_prediction['intent']) % 1000
                else:
                    intent_code = intent_prediction.get('intent', 0)
                intent_result = {
                    'code': intent_prediction.get('intent', 'unknown'),
                    'confidence': intent_prediction.get('confidence', 0.0),
                    'intent_code': intent_code,
                    'intent_name': intent_prediction.get('intent', 'unknown')
                }
                # 优先判断greeting/chitchat
                greeting_keywords = ['你好', '您好', '在吗', '早上好', '晚上好', '谢谢', '再见', '拜拜', '你是谁', '你能做什么', '很高兴认识你']
                chitchat_keywords = ['哈哈', '呵呵', '嘿嘿', '聊聊', '无聊', '开心', '笑', '有趣']
                if intent_result['code'] == 'unknown' or intent_result['confidence'] < 0.3:
                    if any(kw in user_message for kw in greeting_keywords):
                        intent_result = {
                            'code': 'greeting',
                            'confidence': 1.0,
                            'intent_code': 901,
                            'intent_name': 'greeting'
                        }
                        print(f"规则优先识别为greeting: {intent_result}")
                    elif any(kw in user_message for kw in chitchat_keywords):
                        intent_result = {
                            'code': 'chitchat',
                            'confidence': 1.0,
                            'intent_code': 902,
                            'intent_name': 'chitchat'
                        }
                        print(f"规则优先识别为chitchat: {intent_result}")
                    else:
                        intent_result = infer_intent_from_keywords(user_message)
                        print(f"关键词推断意图: {intent_result}")
            except Exception as e:
                print(f"意图识别错误: {e}")
                # 规则优先判断
                greeting_keywords = ['你好', '您好', '在吗', '早上好', '晚上好', '谢谢', '再见', '拜拜', '你是谁', '你能做什么', '很高兴认识你']
                chitchat_keywords = ['哈哈', '呵呵', '嘿嘿', '聊聊', '无聊', '开心', '笑', '有趣']
                if any(kw in user_message for kw in greeting_keywords):
                    intent_result = {
                        'code': 'greeting',
                        'confidence': 1.0,
                        'intent_code': 901,
                        'intent_name': 'greeting'
                    }
                    print(f"规则优先识别为greeting: {intent_result}")
                elif any(kw in user_message for kw in chitchat_keywords):
                    intent_result = {
                        'code': 'chitchat',
                        'confidence': 1.0,
                        'intent_code': 902,
                        'intent_name': 'chitchat'
                    }
                    print(f"规则优先识别为chitchat: {intent_result}")
                else:
                    intent_result = infer_intent_from_keywords(user_message)
                    print(f"关键词推断意图: {intent_result}")
        else:
            intent_result = {
                'code': 'unknown',
                'confidence': 0.0,
                'intent_code': 0,
                'intent_name': '未知意图'
            }
        
        # 2. 选择合适的提示词模板
        template = None
        if prompt_manager and intent_result:
            try:
                template = prompt_manager.select_template(user_message, intent_result)
                # 修复模板名日志打印，兼容 metadata.name
                if template:
                    template_name = template.get('name') or (template.get('metadata', {}).get('name')) or 'unknown'
                else:
                    template_name = 'None'
                print(f"选择的模板: {template_name}")
            except Exception as e:
                print(f"模板选择错误: {e}")
        
        # 3. 生成AI回复
        try:
            if template and prompt_manager:
                # 使用动态模板生成回复
                context = {'user_message': user_message}
                prompt_content = prompt_manager.fill_template(template, context)
                system_prompt = prompt_manager.get_system_prompt(template)
            else:
                # 使用默认提示词
                system_prompt = "你是一个专业的AI健康助手，名叫小健。请用友好、专业的语气回答用户的健康相关问题。如果问题涉及严重健康问题，请建议用户咨询专业医生。"
                prompt_content = f"用户问题: {user_message}\n\n请提供专业、友好的回答。"
            
            print(f"使用的系统提示: {system_prompt[:100]}...")
            print(f"使用的用户提示: {prompt_content[:100]}...")
            
            # 调用Together AI生成回复
            response = together_client.chat.completions.create(
                model="meta-llama/Llama-3.2-11B-Vision-Instruct-Turbo",
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": prompt_content
                    }
                ],
                max_tokens=800,
                temperature=0.7
            )
            
            ai_response = response.choices[0].message.content
            print(f"AI回复: {ai_response[:100]}...")
            
            return jsonify({
                'message': ai_response,
                'intent': intent_result,
                'template_used': template.get('name') if template else 'default',
                'timestamp': datetime.now().isoformat()
            })
            
        except Exception as e:
            print(f"生成AI回复时出错: {e}")
            # 降级到预设回复
            fallback_responses = {
                'health_consultation': '感谢您的咨询。对于健康问题，我建议您详细描述症状，这样我能提供更准确的建议。如果症状严重，请及时就医。',
                'report_analysis': '我可以帮您分析健康报告。请上传您的报告文件，我会为您详细解读各项指标。',
                'health_advice': '我很乐意为您提供健康建议。请告诉我您的具体情况或关心的健康问题。',
                'emergency': '⚠️ 如果您遇到紧急健康状况，请立即拨打急救电话120或前往最近的医院急诊科！',
                'unknown': '您好！我是小健，您的AI健康助手。我可以帮您解答健康问题、分析体检报告、提供健康建议等。请告诉我您需要什么帮助？'
            }
            
            intent_code = str(intent_result.get('code', 'unknown')) if intent_result else 'unknown'
            ai_response = fallback_responses.get(intent_code, fallback_responses['unknown'])
            
            return jsonify({
                'message': ai_response,
                'intent': intent_result,
                'template_used': 'fallback',
                'timestamp': datetime.now().isoformat()
            })
    
    except Exception as e:
        print(f"聊天API错误: {e}")
        return jsonify({
            'code': 500,
            'error': '服务器内部错误',
            'message': '抱歉，我现在遇到了一些技术问题。请稍后再试，或者尝试重新描述您的问题。'
        }), 500
# 在文件末尾添加
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)

@app.route('/api/debug/templates', methods=['GET'])
def debug_templates():
    """调试路由，用于查看模板和意图映射"""
    if not prompt_manager:
        return jsonify({'error': '提示词管理器未初始化'}), 500
        
    try:
        # 获取所有模板信息
        templates_info = {}
        for template_id, template in prompt_manager.templates.items():
            templates_info[template_id] = {
                'name': template.get('metadata', {}).get('name', 'Unknown'),
                'applicable_intents': template.get('metadata', {}).get('applicable_intents', []),
                'applicable_intent_names': template.get('metadata', {}).get('applicable_intent_names', [])
            }
            
        # 获取意图映射
        intent_mappings = {
            'intent_code_to_template': prompt_manager.intent_to_template_map,
            'intent_name_to_template': prompt_manager.intent_name_to_template
        }
        
        return jsonify({
            'templates': templates_info,
            'mappings': intent_mappings,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': f'获取模板信息时出错: {str(e)}'}), 500


