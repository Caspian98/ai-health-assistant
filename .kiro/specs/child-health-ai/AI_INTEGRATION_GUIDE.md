# AI API 集成指南

本指南详细说明如何将真实的AI API集成到儿童健康AI助手系统中。

## 支持的AI服务提供商

### 1. OpenAI (推荐)

#### 配置步骤：

1. **获取API密钥**
   - 访问 [OpenAI Platform](https://platform.openai.com/)
   - 注册账户并获取API密钥

2. **环境变量配置**
   ```bash
   # .env 文件
   AI_MODEL_ENDPOINT=https://api.openai.com/v1/chat/completions
   AI_MODEL_API_KEY=sk-your-openai-api-key-here
   AI_MODEL_TIMEOUT=30
   AI_MODEL_MAX_RETRIES=3
   ```

3. **模型选择**
   - `gpt-3.5-turbo` (推荐，性价比高)
   - `gpt-4` (更强能力，成本更高)
   - `gpt-4-turbo` (平衡选择)

#### 成本估算：
- GPT-3.5-turbo: ~$0.002/1K tokens
- GPT-4: ~$0.03/1K tokens
- 预计每次咨询消耗 500-1000 tokens

### 2. Anthropic Claude

#### 配置步骤：

1. **获取API密钥**
   - 访问 [Anthropic Console](https://console.anthropic.com/)
   - 申请API访问权限

2. **环境变量配置**
   ```bash
   # .env 文件
   AI_MODEL_ENDPOINT=https://api.anthropic.com/v1/messages
   AI_MODEL_API_KEY=sk-ant-your-anthropic-api-key-here
   AI_MODEL_TIMEOUT=30
   AI_MODEL_MAX_RETRIES=3
   ```

3. **模型选择**
   - `claude-3-haiku-20240307` (快速，低成本)
   - `claude-3-sonnet-20240229` (推荐，平衡)
   - `claude-3-opus-20240229` (最强能力)

### 3. 本地模型 (Ollama/vLLM)

#### 配置步骤：

1. **安装Ollama**
   ```bash
   # macOS/Linux
   curl -fsSL https://ollama.ai/install.sh | sh
   
   # 下载模型
   ollama pull llama2
   ollama pull mistral
   ```

2. **环境变量配置**
   ```bash
   # .env 文件
   AI_MODEL_ENDPOINT=http://localhost:11434/api/generate
   AI_MODEL_API_KEY=  # 本地模型不需要API密钥
   AI_MODEL_TIMEOUT=60
   AI_MODEL_MAX_RETRIES=2
   ```

3. **推荐模型**
   - `llama2:7b` (轻量级)
   - `mistral:7b` (性能好)
   - `llama2:13b` (更强能力)

## 快速配置指南

### 方法1：使用OpenAI (最简单)

1. **修改 `.env` 文件**
   ```bash
   cp .env.template .env
   nano .env
   ```

2. **填入OpenAI配置**
   ```bash
   AI_MODEL_ENDPOINT=https://api.openai.com/v1/chat/completions
   AI_MODEL_API_KEY=sk-your-actual-openai-key-here
   AI_MODEL_TIMEOUT=30
   AI_MODEL_MAX_RETRIES=3
   ```

3. **重启应用**
   ```bash
   # 开发环境
   python run.py
   
   # 生产环境
   docker-compose -f docker-compose.prod.yml restart app
   ```

### 方法2：使用本地模型 (免费)

1. **安装并启动Ollama**
   ```bash
   # 安装Ollama
   curl -fsSL https://ollama.ai/install.sh | sh
   
   # 下载模型
   ollama pull llama2:7b
   
   # 启动服务 (默认端口11434)
   ollama serve
   ```

2. **修改配置**
   ```bash
   AI_MODEL_ENDPOINT=http://localhost:11434/api/generate
   AI_MODEL_API_KEY=
   AI_MODEL_TIMEOUT=60
   AI_MODEL_MAX_RETRIES=2
   ```

3. **重启应用**

## 高级配置

### 1. 自定义AI提供商

如果你使用其他AI服务，可以扩展 `AIClientFactory`：

```python
# app/services/ai_client.py

class CustomAIClient(BaseAIClient):
    def generate_response(self, prompt: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        # 实现你的自定义AI调用逻辑
        pass

# 在工厂类中添加
def create_client(provider: str = None, **kwargs) -> BaseAIClient:
    # ... 现有代码 ...
    elif provider == 'custom':
        return CustomAIClient(**kwargs)
```

### 2. 模型参数调优

在AI客户端中调整参数：

```python
# OpenAI参数调优
payload = {
    "model": self.model,
    "messages": messages,
    "max_tokens": 1500,      # 增加输出长度
    "temperature": 0.5,      # 降低随机性，更一致的回答
    "top_p": 0.8,           # 核采样参数
    "frequency_penalty": 0.1, # 减少重复
    "presence_penalty": 0.1   # 鼓励新话题
}
```

### 3. 提示词优化

修改系统提示词以获得更好的回答：

```python
system_prompt = """
你是一个专业的儿童健康成长AI助手，具有以下特点：
1. 基于循证医学和儿童发展心理学知识
2. 提供安全、实用的育儿建议
3. 根据儿童年龄段给出针对性指导
4. 遇到紧急情况时建议寻求专业医疗帮助
5. 语言温和、易懂，适合家长理解

请始终遵循以下原则：
- 安全第一，不提供可能有害的建议
- 承认知识局限，不替代专业医疗诊断
- 鼓励家长观察和理解孩子的个体差异
"""
```

## 测试和验证

### 1. 基础功能测试

```bash
# 测试AI客户端
python -c "
from app.services.ai_client import get_ai_client
client = get_ai_client()
result = client.generate_response('我的孩子2岁了，不爱吃蔬菜怎么办？')
print(result)
"
```

### 2. 集成测试

```bash
# 运行完整的聊天测试
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "我的孩子3岁，最近不爱吃饭",
    "child_id": "test-child-id"
  }'
```

### 3. 性能测试

```bash
# 运行性能监控
python scripts/performance_monitor.py --duration 60
```

## 故障排除

### 常见问题

1. **API密钥错误**
   ```
   错误：401 Unauthorized
   解决：检查API密钥是否正确，是否有足够的配额
   ```

2. **网络连接问题**
   ```
   错误：Connection timeout
   解决：检查网络连接，增加超时时间
   ```

3. **模型不存在**
   ```
   错误：Model not found
   解决：检查模型名称是否正确，是否有访问权限
   ```

4. **本地模型无响应**
   ```
   错误：Connection refused
   解决：确保Ollama服务正在运行：ollama serve
   ```

### 调试技巧

1. **启用详细日志**
   ```bash
   export LOG_LEVEL=DEBUG
   ```

2. **查看AI调用日志**
   ```bash
   tail -f /var/log/child_health/app.log | grep "AI"
   ```

3. **测试API连接**
   ```bash
   # 测试OpenAI
   curl -H "Authorization: Bearer $AI_MODEL_API_KEY" \
        https://api.openai.com/v1/models
   
   # 测试本地模型
   curl http://localhost:11434/api/tags
   ```

## 成本优化建议

### 1. 缓存策略
- 启用AI推理结果缓存（已实现）
- 相似问题复用缓存结果
- 设置合理的缓存过期时间

### 2. 请求优化
- 使用批处理减少API调用
- 优化提示词长度
- 设置合理的max_tokens限制

### 3. 模型选择
- 开发环境使用本地模型
- 生产环境根据需求选择合适的模型
- 考虑使用更便宜的模型处理简单问题

## 安全考虑

### 1. API密钥安全
- 不要在代码中硬编码API密钥
- 使用环境变量或密钥管理服务
- 定期轮换API密钥

### 2. 内容过滤
- 对AI生成的内容进行安全检查
- 过滤不适宜的内容
- 添加医疗免责声明

### 3. 数据隐私
- 不要将敏感的儿童信息发送给第三方AI服务
- 考虑使用本地模型处理敏感数据
- 遵循相关的数据保护法规

## 监控和维护

### 1. 性能监控
- 监控API响应时间
- 跟踪API调用成功率
- 监控成本使用情况

### 2. 质量监控
- 定期评估AI回答质量
- 收集用户反馈
- 持续优化提示词

### 3. 成本监控
- 设置API使用限额
- 监控每日/每月成本
- 优化高成本的使用模式

---

**注意**：在生产环境中使用AI服务前，请确保：
1. 已充分测试AI回答的质量和安全性
2. 设置了适当的成本控制措施
3. 遵循了相关的法律法规和隐私政策
4. 建立了监控和告警机制