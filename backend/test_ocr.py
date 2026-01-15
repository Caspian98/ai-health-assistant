import pytesseract
from PIL import Image
import os
import sys

def test_ocr(image_path):
    """测试OCR功能"""
    try:
        print(f"正在处理图片: {image_path}")
        image = Image.open(image_path)
        print(f"图片已成功打开，尺寸: {image.size}, 格式: {image.format}")
        
        # 尝试不同的语言配置
        text_chi_eng = pytesseract.image_to_string(image, lang='chi_sim+eng')
        text_eng = pytesseract.image_to_string(image, lang='eng')
        text_chi = pytesseract.image_to_string(image, lang='chi_sim')
        
        print("\n=== 中文+英文 OCR 结果 ===\n")
        print(f"提取的文本长度: {len(text_chi_eng)}")
        print(f"提取的文本: {text_chi_eng[:500]}")
        
        print("\n=== 仅英文 OCR 结果 ===\n")
        print(f"提取的文本长度: {len(text_eng)}")
        print(f"提取的文本: {text_eng[:500]}")
        
        print("\n=== 仅中文 OCR 结果 ===\n")
        print(f"提取的文本长度: {len(text_chi)}")
        print(f"提取的文本: {text_chi[:500]}")
        
        # 尝试图片预处理
        print("\n=== 尝试图片预处理 ===\n")
        # 转换为灰度图
        gray_image = image.convert('L')
        # 二值化处理
        threshold = 150
        binary_image = gray_image.point(lambda x: 0 if x < threshold else 255, '1')
        
        # 对预处理后的图片进行OCR
        text_preprocessed = pytesseract.image_to_string(binary_image, lang='chi_sim+eng')
        print(f"预处理后提取的文本长度: {len(text_preprocessed)}")
        print(f"预处理后提取的文本: {text_preprocessed[:500]}")
        
        # 返回OCR结果，以便在主函数中使用
        return True, {
            "chi_eng": text_chi_eng,
            "eng": text_eng,
            "chi": text_chi,
            "preprocessed": text_preprocessed
        }
    except Exception as e:
        print(f"OCR测试错误: {str(e)}")
        return False, None

# 在文件末尾添加
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("使用方法: python test_ocr.py <图片路径>")
        sys.exit(1)
    
    image_path = sys.argv[1]
    if not os.path.exists(image_path):
        print(f"错误: 文件不存在 {image_path}")
        sys.exit(1)
    
    success, ocr_results = test_ocr(image_path)
    if success:
        print("\nOCR测试完成")
    else:
        print("\nOCR测试失败")
        sys.exit(1)
    
    # 添加结构化解析测试
    print("\n=== 结构化解析测试 ===")
    try:
        # 导入解析函数（如果在同一文件中）
        from app import parse_health_report
        # 使用从test_ocr函数返回的结果
        structured_data = parse_health_report(ocr_results["chi_eng"])
        import json
        print(json.dumps(structured_data, ensure_ascii=False, indent=2))
    except ImportError:
        print("无法导入parse_health_report函数，请确保它在app.py中并且可导入")
    except Exception as e:
        print(f"结构化解析测试失败: {str(e)}")
    
    # 添加AI分析测试
    print("\n=== AI分析测试 ===")
    try:
        # 导入分析函数
        from app import analyze_health_report
        # 使用结构化数据进行AI分析
        analysis_result = analyze_health_report(structured_data)
        print("AI分析结果:")
        if "ai_analysis" in analysis_result:
            print(analysis_result["ai_analysis"])
        elif "error" in analysis_result:
            print(f"分析出错: {analysis_result['error']}")
        else:
            print("未返回分析结果")
    except ImportError:
        print("无法导入analyze_health_report函数，请确保它在app.py中并且可导入")
    except Exception as e:
        print(f"AI分析测试失败: {str(e)}")