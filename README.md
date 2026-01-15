# AI Health Assistant 项目
## 项目概述
AI Health Assistant 是一个基于人工智能的健康助手应用，旨在帮助用户管理健康数据、识别意图并提供相关建议。该项目包括后端服务（使用 Python 实现）、前端界面（基于 HTML/CSS/JS）、数据库支持以及模型训练组件。主要功能涉及意图识别、数据收集、OCR 处理等，适用于微信小程序或类似环境。

## 技术栈
- 后端 ：Python (Flask 或类似框架，参考 app.py )，包括意图识别模型 ( intent_recognition.py )、增强意图模型 ( enhanced_intent_model.py )、日志配置 ( logging_config.py ) 等。
- 前端 ：HTML ( index.html )、CSS ( style.css )、JavaScript ( script.js )，包含图像资源 ( images/ )。
- 数据库 ：SQLite 或类似 ( health_assistant.db ，初始化脚本 init_db.py 和 schema.sql )。
- 模型 ：Pickle 格式的意图模型 ( enhanced_intent_model.pkl 等)，训练脚本 ( train_intent_model.py )。
- 其他 ：Docker 支持 ( Dockerfile 、 docker-compose.yml )、环境配置 ( .env )、上传目录 ( uploads/ ) 用于存储用户文件（如 PDF、JPEG）。

## 目录结构
/Users/chengxiaoqi/WeChatProjects/ai-health-assistant/
├── .gitignore
├── Dockerfile
├── README.md
├── backend/
│   ├── .env
│   ├── .env.example
│   ├── app.py
│   ├── create_enhanced_training_data.py
│   ├── create_enhanced_training_data_v2.py
│   ├── create_training_data.py
│   ├── data_collector.py
│   ├── enhanced_intent_model.py
│   ├── enhanced_training_data.csv
│   ├── enhanced_training_data_v2.csv
│   ├── init_db.py
│   ├── intent_recognition.py
│   ├── logging_config.py
│   ├── models/
│   │   ├── enhanced_intent_model.pkl
│   │   ├── intent_model.pkl
│   │   └── intent_vectorizer.pkl
│   ├── prompts/
│   │   ├── prompt_manager.py
│   │   └── templates/
│   ├── requirements.txt
│   ├── schema.sql
│   ├── test_ocr.py
│   ├── train_intent_model.py
│   ├── training_data.csv
│   ├── uploads/ (用户上传文件目录)
│   └── venv/ (虚拟环境)
├── backup/
├── database/
│   ├── health_assistant.db
├── docker-compose.yml
├── enhanced_training_data_v2.csv
├── frontend/
│   ├── images/
│   ├── index.html
│   ├── script.js
│   └── style.css
├── logs/
│   └── prompt_evaluation.log
├── models/
│   └── enhanced_intent_model.pkl
└── uploads/ (额外上传目录)

## 安装指南
1. 克隆仓库 ：
git clone <repository-url>
cd ai-health-assistant
2. 后端设置 ：
   - 进入 backend/ 目录。
   - 创建虚拟环境： python -m venv venv 。
   - 激活虚拟环境： source venv/bin/activate 。
   - 安装依赖： pip install -r requirements.txt 。
   - 配置环境变量：复制 .env.example 到 .env 并填写必要值（如 API 密钥）。
   - 初始化数据库： python init_db.py 。
3. 模型训练 （可选）：
   - 运行 python train_intent_model.py 以训练意图模型。
4. 前端 ：无需额外安装，直接使用浏览器打开 frontend/index.html 。
5. Docker （可选）：
   - 构建并运行： docker-compose up 。

## 使用说明
- 启动后端 ：在 backend/ 目录运行 python app.py 。
- 意图识别 ：使用 intent_recognition.py 处理用户输入。
- 上传文件 ：通过接口上传 PDF/JPEG 到 uploads/ ，可使用 test_ocr.py 测试 OCR 功能。
- 日志查看 ：检查 logs/prompt_evaluation.log 或使用 view_evaluation_logs.py。

## 功能详情
- 意图识别 ：基于训练数据 ( training_data.csv ) 和模型，提供增强版本 ( enhanced_intent_model.py )。
- 数据收集 ： data_collector.py 用于收集用户健康数据。
- 提示管理 ： prompts/prompt_manager.py 处理动态提示模板。
- OCR 测试 ： test_ocr.py 用于处理上传的图像/PDF。

## 贡献指南
1. Fork 仓库。
2. 创建特性分支： git checkout -b feature/new-feature 。
3. 提交更改： git commit -m 'Add new feature' 。
4. 推送分支： git push origin feature/new-feature 。
5. 创建 Pull Request。

## 许可证
MIT License （假设为 MIT，如有不同请更新）。