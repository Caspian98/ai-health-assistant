# 儿童健康成长AI助手

一个为0-18岁儿童提供个性化健康成长建议的AI助手系统。

## 项目结构

```
├── app/                          # 应用主目录
│   ├── __init__.py              # 应用初始化
│   ├── config.py                # 配置文件
│   ├── database.py              # 数据库管理
│   ├── schema.sql               # 数据库架构
│   ├── models/                  # 数据模型
│   │   ├── __init__.py
│   │   ├── base.py              # 基础模型类
│   │   ├── child.py             # 儿童档案模型
│   │   ├── growth_record.py     # 成长记录模型
│   │   └── progress_tracking.py # 进度跟踪模型
│   ├── repositories/            # 数据访问层
│   │   ├── __init__.py
│   │   ├── base_repository.py   # 基础数据访问类
│   │   ├── child_repository.py  # 儿童档案数据访问
│   │   ├── growth_record_repository.py # 成长记录数据访问
│   │   └── progress_tracking_repository.py # 进度跟踪数据访问
│   └── api/                     # API接口
│       ├── __init__.py
│       ├── children.py          # 儿童档案API
│       └── health.py            # 健康检查API
├── run.py                       # 应用启动文件
├── requirements.txt             # 依赖包列表
├── test_basic.py               # 基础功能测试
├── design.md                   # 设计文档
├── requirements.md             # 需求文档
└── tasks.md                    # 任务列表
```

## 核心功能

### 1. 儿童档案管理
- 创建和管理多个儿童档案
- 自动年龄计算和年龄段分类
- 特殊情况记录和管理

### 2. 数据模型
- **儿童档案 (Child)**: 存储儿童基本信息、年龄段、特殊情况
- **成长记录 (GrowthRecord)**: 记录咨询、里程碑、关注事项
- **进度跟踪 (ProgressTracking)**: 跟踪建议实施效果和进度

### 3. 数据库设计
- SQLite数据库，支持开发和测试
- 三个核心表：children, growth_records, progress_tracking
- 完整的索引设计，优化查询性能

## 安装和运行

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 运行应用
```bash
python run.py
```

应用将在 http://localhost:5000 启动

### 3. 运行测试
```bash
python test_basic.py
```

## API接口

### 儿童档案管理
- `POST /api/children` - 创建儿童档案
- `GET /api/children/{child_id}` - 获取儿童档案
- `PUT /api/children/{child_id}` - 更新儿童档案
- `GET /api/children` - 获取儿童列表
- `DELETE /api/children/{child_id}` - 删除儿童档案

### 系统接口
- `GET /api/health` - 健康检查
- `GET /api/version` - 版本信息

## 年龄段分类

- **0-6岁（早期发展期）**: 0-72个月
  - 0-12个月：婴儿期
  - 13-36个月：幼儿期  
  - 37-72个月：学龄前期
- **6-12岁（学龄期）**: 73-144个月
- **12-18岁（青春期）**: 145-216个月

## 开发说明

### 配置环境
- 开发环境：使用 `DevelopmentConfig`
- 测试环境：使用 `TestingConfig` 
- 生产环境：使用 `ProductionConfig`

### 数据模型特性
- 自动ID生成（UUID）
- 创建和更新时间戳
- JSON字段序列化支持
- 数据验证机制

### 数据访问层
- 基于Repository模式
- 统一的CRUD操作
- 专门的查询方法
- 错误处理机制

## 下一步开发

根据tasks.md中的实施计划，接下来需要实现：
1. 意图识别系统扩展
2. 年龄段知识库构建
3. 定制化建议生成
4. 进度跟踪和反馈系统
5. 安全和隐私保护机制

## 许可证

本项目仅用于学习和开发目的。