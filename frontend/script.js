// 健康助手主题标签配置
const TOPIC_TAGS = [
    "体检报告解读", "血脂异常", "肝功能", "心电图", "慢性病风险", "饮食建议", "运动建议", "睡眠问题", "心理健康", "肿瘤标志物", "血压", "尿常规", "甲状腺", "糖尿病", "骨密度"
];

// 主应用组件
function ChatApp() {
    const [messages, setMessages] = React.useState([
        { id: 1, text: "您好，我是AI助手小健，请上传体检报告或输入健康问题~", isAI: true }
    ]);
    const [inputText, setInputText] = React.useState("");
    const [showModal, setShowModal] = React.useState(false);
    const [modalMessage, setModalMessage] = React.useState("");
    const [isTyping, setIsTyping] = React.useState(false);
    const [processingFile, setProcessingFile] = React.useState(false); // 新增：文件处理状态
    const chatContainerRef = React.useRef(null);

    // 自动滚动到底部
    React.useEffect(() => {
        if (chatContainerRef.current) {
            chatContainerRef.current.scrollTop = chatContainerRef.current.scrollHeight;
        }
    }, [messages, isTyping]);

    // 在ChatApp组件中添加意图状态
    const [lastIntent, setLastIntent] = React.useState(null);
    
    // 处理意图动作的函数（已移到组件内部）
    const handleIntentAction = (intentCode) => {
        switch(intentCode) {
            case 201:
                setModalMessage("您是否想上传体检报告？可以点击下方的上传按钮。");
                setShowModal(true);
                break;
            case 301:
                break;
            case 302:
                break;
            case 501:
            case 502:
                setModalMessage("您的问题可能涉及紧急健康情况，建议立即咨询医生或拨打急救电话。");
                setShowModal(true);
                break;
            default:
                break;
        }
    };

    // 获取意图名称的函数（已移到组件内部）
    const getIntentName = (intentCodeOrString) => {
        // 支持数字和字符串意图
        const intentMap = {
            101: "一般健康咨询",
            102: "疾病信息",
            103: "健康指标",
            104: "药物信息",
            201: "上传报告",
            202: "分析报告",
            203: "比较报告",
            204: "历史报告",
            301: "饮食建议",
            302: "运动建议",
            303: "生活方式",
            304: "疾病预防",
            401: "帮助请求",
            402: "用户反馈",
            403: "系统设置",
            404: "问候",
            501: "紧急症状",
            502: "紧急帮助",
            'info_general': "一般健康咨询",
            'urgent_symptom': "紧急症状",
            'system_help': "帮助请求",
            'advice_diet': "饮食建议",
            'advice_exercise': "运动建议",
            'report_upload': "上传报告",
            'health_consultation': "健康咨询",
            'health_advice': "健康建议"
        };
        return intentMap[intentCodeOrString] || "未知意图";
    };
    
    // 显示AI正在思考的状态
    // 删除这个函数
    // const showThinkingStatus = () => {
    //     const thinkingMessage = {
    //         id: Date.now(),
    //         text: "🤔 小健正在深度思考中，请稍候...",
    //         isAI: true,
    //         isThinking: true
    //     };
    //     setMessages(prev => [...prev, thinkingMessage]);
    //     return thinkingMessage.id;
    // };
    
    // 删除这个函数
    // const removeThinkingStatus = (thinkingId) => {
    //     setMessages(prev => prev.filter(msg => msg.id !== thinkingId));
    // };
    
    // 修改发送用户消息函数
    const sendUserMessage = (text) => {
        if (!text.trim()) return;
        
        // 添加用户消息到聊天
        setMessages(prev => [...prev, { id: prev.length + 1, text, isAI: false }]);
        
        // 只使用 isTyping 状态，删除 showThinkingStatus 调用
        // const thinkingId = showThinkingStatus();  // 删除这行
        setIsTyping(true);
        
        // 调用后端API
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 120000);  // 修改为 120 秒
        
        fetch('http://localhost:5002/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message: text }),
            signal: controller.signal
        })
        .then(response => {
            clearTimeout(timeoutId);
            if (!response.ok) {
                throw new Error('网络响应不正常');
            }
            return response.json();
        })
        .then(data => {
            // 删除移除思考状态的调用
            // removeThinkingStatus(thinkingId);  // 删除这行
            
            // 添加调试信息
            console.log("原始AI回复:", data.message);
            console.log("格式化后:", formatAIResponse(data.message));
            
            // 保存意图信息
            if (data.intent) {
                setLastIntent(data.intent);
                
                // 根据意图代码执行特定操作
                handleIntentAction(data.intent.code);
            }
            
            // 添加AI回复到聊天
            setMessages(prev => [...prev, {
                id: prev.length + 1,
                text: formatAIResponse(data.message),
                isAI: true,
                intent: data.intent // 直接保存后端返回的intent对象
            }]);
        })
        .catch(error => {
            clearTimeout(timeoutId);
            // 删除移除思考状态的调用
            // removeThinkingStatus(thinkingId);  // 删除这行
            
            // 处理错误情况
            setMessages(prev => [...prev, {
                id: prev.length + 1,
                text: error.name === 'AbortError' ? 
                    "请求超时，AI思考时间较长，请稍后再试或简化问题。" : 
                    "抱歉，我暂时无法回答您的问题，请稍后再试。",
                isAI: true
            }]);
            console.error('发送消息错误:', error);
        })
        .finally(() => {
            // 无论成功或失败，都关闭输入状态
            setIsTyping(false);
        });
    };

    // 处理发送按钮点击
    const handleSendMessage = () => {
        if (inputText.trim()) {
            sendUserMessage(inputText);
            setInputText("");
        }
    };

    // 处理标签点击
    const handleTagClick = (tag) => {
        sendUserMessage(tag);
    };

    // 处理文件上传
    const handleFileUpload = (type) => {
        // 创建一个隐藏的文件输入元素
        const fileInput = document.createElement('input');
        fileInput.type = 'file';
        fileInput.accept = type === 'PDF' ? '.pdf' : '.jpg,.jpeg,.png';
        fileInput.style.display = 'none';
        
        // 当用户选择文件后触发
        fileInput.onchange = (e) => {
            const file = e.target.files[0];
            if (!file) return;
            
            // 添加用户上传文件的消息
            setMessages(prev => [...prev, { 
                id: prev.length + 1, 
                text: `上传${type}文件: ${file.name}`, 
                isAI: false,
                file: file
            }]);
            
            // 显示AI正在处理的消息
            setProcessingFile(true);
            setMessages(prev => [...prev, { 
                id: prev.length + 1, 
                text: `正在处理您上传的${type}文件，请稍等...`, 
                isAI: true,
                isProcessing: true
            }]);
            
            // 创建FormData对象
            const formData = new FormData();
            formData.append('file', file);
            
            // 发送文件到后端
            fetch('http://localhost:5002/api/upload', {
                method: 'POST',
                body: formData
            })
            .then(response => {
                if (!response.ok) {
                    throw new Error('文件上传失败');
                }
                return response.json();
            })
            .then(data => {
                // 更新处理状态消息
                setMessages(prev => prev.map(msg => 
                    msg.isProcessing ? 
                    { ...msg, text: `文件上传成功，正在分析内容...`, isProcessing: true } : 
                    msg
                ));
                
                // 发送分析请求
                return fetch('http://localhost:5002/api/analyze', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ filename: data.filename })
                });
            })
            .then(response => {
                if (!response.ok) {
                    throw new Error('分析请求失败');
                }
                return response.json();
            })
            .then(analysisData => {
                // 移除处理中的消息
                setMessages(prev => prev.filter(msg => !msg.isProcessing));
                setProcessingFile(false);
                
                // 添加AI回复，显示分析结果
                const analysisResult = analysisData.analysis;
                
                // 检查是否有错误
                if (analysisData.error || (analysisResult && analysisResult.error)) {
                    const errorMsg = analysisData.error || analysisResult.error;
                    setMessages(prev => [...prev, {
                        id: prev.length + 1,
                        text: `分析出错: ${errorMsg}\n\n您可以尝试:\n1. 上传更清晰的图片\n2. 确保图片包含完整的报告内容\n3. 尝试不同类型的报告`,
                        isAI: true
                    }]);
                    return;
                }
                
                // 增强对analysisResult的检查
                if (!analysisResult) {
                    setMessages(prev => [...prev, {
                        id: prev.length + 1,
                        text: `分析出错: 服务器返回了无效的分析结果`,
                        isAI: true
                    }]);
                    return;
                }
                
                // 如果有AI分析结果
                let aiMessage = "";
                if (analysisResult && analysisResult.analysis) {
                    aiMessage = formatAIResponse(analysisResult.analysis);
                } 
                // 如果只有结构化数据，没有AI分析
                else if (analysisResult && analysisResult.structured_data) {
                    const reportData = analysisResult.structured_data;
                    
                    aiMessage = `**${reportData.report_type || "健康报告"}分析**\n\n`;
                    
                    // 添加元数据信息
                    if (reportData.metadata && Object.keys(reportData.metadata).length > 0) {
                        aiMessage += "**报告信息：**\n";
                        for (const [key, value] of Object.entries(reportData.metadata)) {
                            aiMessage += `- ${key}: ${value}\n`;
                        }
                        aiMessage += "\n";
                    }
                    
                    // 添加指标数据
                    if (reportData.indicators && reportData.indicators.length > 0) {
                        aiMessage += "**检测指标：**\n";
                        for (const indicator of reportData.indicators) {
                            const name = indicator.name || "";
                            const code = indicator.code || "";
                            const value = indicator.value || "未知";
                            const reference = indicator.reference_range || "";
                            const unit = indicator.unit || "";
                            
                            aiMessage += `- ${name}${code ? ` (${code})` : ""}: ${value} ${unit}${reference ? ` (参考范围: ${reference})` : ""}\n`;
                        }
                        aiMessage += "\n";
                    }
                    
                    aiMessage += "*注：这是报告的结构化数据，您可以继续询问我关于这些数据的分析和建议。*";
                } 
                // 如果只有提示信息
                else if (analysisResult && analysisResult.prompt) {
                    aiMessage = analysisResult.prompt;
                }
                // 其他情况
                else {
                    aiMessage = "您的健康报告已上传，但我无法完全理解其中的内容。请告诉我您想了解的具体问题，我会尽力回答。";
                }
                
                setMessages(prev => [...prev, {
                    id: prev.length + 1,
                    text: aiMessage,
                    isAI: true,
                    filename: analysisData.filename // 保存文件名，用于后续查看
                }]);
            })
            .catch(error => {
                // 处理错误
                setProcessingFile(false);
                // 移除处理中的消息
                setMessages(prev => prev.filter(msg => !msg.isProcessing));
                // 添加错误消息
                setMessages(prev => [...prev, {
                    id: prev.length + 1,
                    text: `处理文件时出错: ${error.message}`,
                    isAI: true
                }]);
                console.error('文件处理错误:', error);
            });
        };
        
        // 触发文件选择对话框
        document.body.appendChild(fileInput);
        fileInput.click();
        document.body.removeChild(fileInput);
    };

    // 关闭模态框
    const closeModal = () => {
        setShowModal(false);
        setModalMessage("");
    };

    // AI头像组件
    const AIAvatarSVG = (
        <img className="avatar-ai" src="images/avatar-ai.svg" alt="AI头像" />
    );

    // 用户头像组件
    const UserAvatarSVG = (
        <img className="avatar-user" src="images/avatar-user.svg" alt="用户头像" />
    );

    // 自定义模态框组件
    const CustomModal = ({ message, onClose }) => (
        <div className="fixed inset-0 bg-black/40 backdrop-blur-sm flex items-center justify-center z-50">
            <div className="bg-white/95 backdrop-blur-xl p-8 rounded-3xl shadow-2xl text-center max-w-xs mx-4 border border-white/20">
                <p className="text-lg font-semibold text-gray-700 mb-6">{message}</p>
                <button 
                    onClick={onClose} 
                    className="bg-gradient-to-r from-indigo-500 to-purple-500 hover:from-indigo-600 hover:to-purple-600 text-white px-8 py-3 rounded-xl shadow-lg transition-all duration-200 font-semibold text-base transform hover:scale-105"
                >
                    知道啦
                </button>
            </div>
        </div>
    );

    return (
        <div className="flex flex-col h-full">
            {/* 顶部栏 */}
            <div className="header-gradient text-white p-5 flex items-center rounded-t-2xl shadow-lg">
                <div className="mr-4">{AIAvatarSVG}</div>
                <div>
                    <h1 className="text-xl font-bold">AI助手小健</h1>
                    <p className="text-sm text-white/80">体检分析 · 健康顾问</p>
                </div>
            </div>
            {/* 聊天区 */}
            <div ref={chatContainerRef} className="chat-container chat-bg flex-1 px-4 py-4 flex flex-col gap-3 overflow-y-auto">
                {messages.map(message => (
                    <div key={message.id} className={`flex ${message.isAI ? 'justify-start' : 'justify-end'} items-end`}>
                        {message.isAI && <div className="mr-3">{AIAvatarSVG}</div>}
                        <div className={`message ${message.isAI ? 'ai-message' : 'user-message'} ${message.isProcessing ? 'processing-message' : ''}`}>
                            {/* 如果是文件消息，显示文件图标和名称 */}
                            {message.file && (
                                <div className="file-preview">
                                    <div className="file-icon">
                                        {message.file.type.includes('pdf') ? (
                                            <svg xmlns="http://www.w3.org/2000/svg" className="w-8 h-8" fill="none" stroke="currentColor" strokeWidth="1.5" viewBox="0 0 24 24"><path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M10 9H8"/><path d="M16 13H8"/><path d="M16 17H8"/></svg>
                                        ) : (
                                            <svg xmlns="http://www.w3.org/2000/svg" className="w-8 h-8" fill="none" stroke="currentColor" strokeWidth="1.5" viewBox="0 0 24 24"><rect width="18" height="18" x="3" y="3" rx="2" ry="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21"/></svg>
                                        )}
                                    </div>
                                    <div className="file-info">
                                        <div className="file-name">{message.file.name}</div>
                                        <div className="file-size">{(message.file.size / 1024).toFixed(1)} KB</div>
                                    </div>
                                </div>
                            )}
                            
                            {/* 如果是处理中的消息，显示加载动画 */}
                            {message.isProcessing && (
                                <div className="processing-indicator">
                                    <div className="processing-dot"></div>
                                    <div className="processing-dot"></div>
                                    <div className="processing-dot"></div>
                                </div>
                            )}
                            
                            {/* 消息文本内容 */}
                            <div 
                                className="message-text" 
                                dangerouslySetInnerHTML={{ __html: message.isAI ? message.text : message.text.replace(/\n/g, '<br>') }}
                            ></div>
                            
                            {/* 添加意图标签 */}
                            {message.isAI && message.intent && (
                                <div className="intent-tag">
                                    {getIntentName(message.intent.code)} ({Math.round(message.intent.confidence * 100)}%)
                                </div>
                            )}
                            
                            {/* 如果有文件名，添加查看按钮 */}
                            {message.filename && (
                                <div className="view-file-button">
                                    <a 
                                        href={`http://localhost:5002/api/files/${message.filename}`} 
                                        target="_blank" 
                                        rel="noopener noreferrer"
                                        className="view-file-link"
                                    >
                                        查看原始文件
                                    </a>
                                </div>
                            )}
                        </div>
                        {!message.isAI && <div className="ml-3">{UserAvatarSVG}</div>}
                    </div>
                ))}
                {isTyping && (
                    <div className="flex justify-start items-end">
                        <div className="mr-3">{AIAvatarSVG}</div>
                        <div className="message ai-message animate-pulse">🤔 小健正在深度思考，请稍候...</div>
                    </div>
                )}
            </div>
            {/* 输入相关区块 */}
            <div className="input-section rounded-b-2xl border-t border-white/20 pt-4 pb-5 px-4">
                {/* 主题标签区：一行横向滚动 */}
                <div className="topic-bar mb-4 flex items-center gap-2">
                    {TOPIC_TAGS.map(tag => (
                        <button
                            key={tag}
                            onClick={() => handleTagClick(tag)}
                            className="inline-block px-4 py-2 bg-gradient-to-r from-purple-100 to-blue-100 text-purple-700 text-sm font-medium rounded-full border border-purple-200/50 hover:from-purple-200 hover:to-blue-200 hover:border-purple-300 focus:outline-none transition-all duration-200 transform hover:scale-105"
                            style={{marginRight: 8}}
                        >
                            {tag}
                        </button>
                    ))}
                </div>
                {/* 输入与发送 */}
                <div className="flex items-center gap-3 mb-4">
                    <input
                        type="text"
                        value={inputText}
                        onChange={e => setInputText(e.target.value)}
                        placeholder="请输入健康问题或上传报告..."
                        className="flex-1 p-4 rounded-xl border border-white/30 focus:outline-none focus:ring-2 focus:ring-purple-300 text-gray-800 bg-white/80 backdrop-blur-sm shadow-lg text-base placeholder-gray-500"
                        onKeyDown={e => e.key === 'Enter' && handleSendMessage()}
                    />
                    <button
                        onClick={handleSendMessage}
                        className="p-4 bg-gradient-to-r from-indigo-500 to-purple-500 hover:from-indigo-600 hover:to-purple-600 text-white rounded-xl shadow-lg transition-all duration-200 font-semibold text-base flex items-center transform hover:scale-105"
                        title="发送"
                    >
                        <svg xmlns="http://www.w3.org/2000/svg" className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" viewBox="0 0 24 24"><path d="m22 2-7 20-4-9-9-4 20-7Z"/><path d="M15 7l-6 6"/></svg>
                        <span className="ml-2 hidden sm:inline">发送</span>
                    </button>
                </div>
                {/* 上传按钮区 */}
                <div className="flex gap-3">
                    <button
                        onClick={() => handleFileUpload("PDF")}
                        className="flex-1 p-4 bg-gradient-to-r from-orange-100 to-red-100 hover:from-orange-200 hover:to-red-200 text-orange-700 rounded-xl shadow-lg transition-all duration-200 font-medium flex items-center justify-center border border-orange-200/50 transform hover:scale-105"
                        title="上传PDF报告"
                    >
                        <svg xmlns="http://www.w3.org/2000/svg" className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" viewBox="0 0 24 24"><path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M10 9H8"/><path d="M16 13H8"/><path d="M16 17H8"/></svg>
                        <span className="ml-2">上传PDF</span>
                    </button>
                    <button
                        onClick={() => handleFileUpload("图片")}
                        className="flex-1 p-4 bg-gradient-to-r from-green-100 to-teal-100 hover:from-green-200 hover:to-teal-200 text-green-700 rounded-xl shadow-lg transition-all duration-200 font-medium flex items-center justify-center border border-green-200/50 transform hover:scale-105"
                        title="上传图片报告"
                    >
                        <svg xmlns="http://www.w3.org/2000/svg" className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" viewBox="0 0 24 24"><rect width="18" height="18" x="3" y="3" rx="2" ry="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21"/></svg>
                        <span className="ml-2">上传图片</span>
                    </button>
                </div>
            </div>
            {showModal && <CustomModal message={modalMessage} onClose={closeModal} />}
        </div>
    );
}

// 删除这两个函数的外部定义
// const handleIntentAction = (intentCode) => { ... };
// const getIntentName = (intentCode) => { ... };

// 只保留这一行
ReactDOM.render(<ChatApp />, document.getElementById('root'));

function formatAIResponse(text) {
    if (!text) return '';
    
    // 预处理：清理文本
    let cleanText = text
        .replace(/\r\n/g, '\n')
        .replace(/[ \t]+/g, ' ')
        .replace(/^[ \t]+|[ \t]+$/gm, '')
        .trim();
    
    // 处理内联的粗体和斜体的函数
    function processInlineFormatting(text) {
        if (!text) return '';
        
        // 先处理转义的星号
        let processed = text.replace(/\\\*/g, '&#42;');
        
        // 处理内联的粗体文本 **文本**，使用非贪婪匹配
        processed = processed.replace(/\*\*(.*?)\*\*/g, '<span style="font-weight:bold;">$1</span>');
        
        // 处理内联的斜体文本 *文本*，使用非贪婪匹配
        processed = processed.replace(/\*(.*?)\*/g, '<span style="font-style:italic;">$1</span>');
        
        // 恢复转义的星号
        processed = processed.replace(/&#42;/g, '*');
        
        return processed;
    }
    
    // 按段落分割
    let paragraphs = cleanText.split(/\n\s*\n+/);
    let result = [];
    
    paragraphs.forEach(paragraph => {
        if (!paragraph.trim()) return;
        
        let lines = paragraph.split('\n').filter(line => line.trim());
        let sectionContent = [];
        
        lines.forEach(line => {
            line = line.trim();
            if (!line) return;
            
            // 处理标题（### 或 ##或 # 开头的标题）
            if (line.match(/^#{1,3}\s+(.+)$/)) {
                let title = line.replace(/^#{1,3}\s+/, '');
                // 处理标题中的内联格式
                title = processInlineFormatting(title);
                sectionContent.push(`<h3 style="font-weight:bold;margin:8px 0;font-size:16px;color:#333;">${title}</h3>`);
            }
            // 处理粗体文本（**文本**）
            else if (line.match(/^\*\*(.+?)\*\*$/)) {
                let title = line.replace(/^\*\*(.+?)\*\*$/, '$1');
                // 处理粗体文本中的内联格式
                title = processInlineFormatting(title);
                sectionContent.push(`<div style="font-weight:bold;margin:6px 0;color:#333;">${title}</div>`);
            }
            // 处理数字列表
            else if (line.match(/^\d+[.、]\s*(.+)$/)) {
                let match = line.match(/^(\d+)[.、]\s*(.+)$/);
                let content = processInlineFormatting(match[2]);
                sectionContent.push(`<div style="display:flex;margin:4px 0;"><span style="color:#4a5568;margin-right:6px;">${match[1]}</span><span>${content}</span></div>`);
            }
            // 处理带冒号的项目
            else if (line.match(/^([^:：]+)[：:]\s*(.*)$/)) {
                let match = line.match(/^([^:：]+)[：:]\s*(.*)$/); // 移除多余的's'
                let label = processInlineFormatting(match[1]);
                let value = match[2] ? processInlineFormatting(match[2]) : '';
                sectionContent.push(`<div style="margin:4px 0;"><span style="font-weight:500;">${label}：</span>${value}</div>`);
            }
            // 处理列表项（- 或 * 或 • 开头，包括可能的前导空格）
            else if (line.match(/^\s*[•·\-\*－]\s*(.+)$/)) {
                let content = line.replace(/^\s*[•·\-\*－]\s*/, '');
                // 处理列表项中的内联格式
                content = processInlineFormatting(content);
                sectionContent.push(`<div style="display:flex;margin:4px 0;"><span style="margin-right:6px;color:#4a5568;">•</span><span>${content}</span></div>`);
            }
            // 处理建议内容
            else if (line.match(/(建议|推荐|注意|提醒)[：:](.+)/)) {
                let match = line.match(/(建议|推荐|注意|提醒)[：:](.+)/);
                let label = processInlineFormatting(match[1]);
                let content = processInlineFormatting(match[2]);
                sectionContent.push(`<div style="margin:4px 0;"><span style="font-weight:500;">${label}：</span>${content}</div>`);
            }
            // 处理异常指标
            else if (line.match(/(异常|偏高|偏低|超标|正常|良好)/)) {
                let style = '';
                if (line.includes('异常') || line.includes('偏高') || line.includes('偏低') || line.includes('超标')) {
                    style = 'color:#e53e3e;';
                } else if (line.includes('正常') || line.includes('良好')) {
                    style = 'color:#38a169;';
                }
                // 处理异常指标中的内联格式
                let content = processInlineFormatting(line);
                sectionContent.push(`<div style="${style}margin:4px 0;">${content}</div>`);
            }
            // 普通文本
            else {
                // 处理内联的粗体和斜体
                let processedLine = processInlineFormatting(line);
                sectionContent.push(`<div style="margin:4px 0;">${processedLine}</div>`);
            }
        });
        
        if (sectionContent.length > 0) {
            result.push(`<div style="margin-bottom:10px;">${sectionContent.join('')}</div>`);
        }
    });
    
    return result.join('');
}