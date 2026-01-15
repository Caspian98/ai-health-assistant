// 聊天功能JavaScript文件

// 使用全局应用对象
const { showAlert, showLoading, hideLoading, apiRequest, formatDateTime } = window.ChildHealthApp;

let currentSessionId = null;

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    initChatPage();
});

function initChatPage() {
    // 绑定表单事件
    bindChatEvents();
    
    // 生成会话ID
    currentSessionId = generateSessionId();
    
    // 自动滚动到底部
    scrollToBottom();
}

function bindChatEvents() {
    // 聊天表单提交
    const chatForm = document.getElementById('chatForm');
    if (chatForm) {
        chatForm.addEventListener('submit', handleSendMessage);
    }
    
    // 消息输入框回车发送
    const messageInput = document.getElementById('messageInput');
    if (messageInput) {
        messageInput.addEventListener('keydown', function(e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                chatForm.dispatchEvent(new Event('submit'));
            }
        });
    }
}

function generateSessionId() {
    return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
}

async function handleSendMessage(event) {
    event.preventDefault();
    
    const form = event.target;
    const messageInput = document.getElementById('messageInput');
    const sendButton = document.getElementById('sendButton');
    const childId = document.getElementById('childId').value;
    const parentId = document.getElementById('parentId').value;
    
    const message = messageInput.value.trim();
    if (!message) return;
    
    // 显示用户消息
    addMessage(message, 'user');
    
    // 清空输入框
    messageInput.value = '';
    
    // 显示加载状态
    const originalContent = showLoading(sendButton);
    
    try {
        // 构建请求数据
        const requestData = {
            message: message,
            parent_id: parentId,
            session_id: currentSessionId
        };
        
        if (childId) {
            requestData.child_id = childId;
        }
        
        // 发送请求
        const response = await apiRequest('/api/chat', {
            method: 'POST',
            body: JSON.stringify(requestData)
        });
        
        // 显示AI回复
        addMessage(response.response, 'assistant', response);
        
        // 如果是紧急情况，显示特殊提醒
        if (response.is_emergency) {
            showEmergencyAlert(response);
        }
        
    } catch (error) {
        console.error('发送消息失败:', error);
        addMessage('抱歉，我暂时无法回复您的消息。请稍后重试。', 'assistant', null, true);
        showAlert(error.message || '发送消息失败，请重试', 'danger');
    } finally {
        hideLoading(sendButton, originalContent);
        scrollToBottom();
    }
}

function addMessage(content, sender, responseData = null, isError = false) {
    const messagesContainer = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}`;
    
    const now = new Date();
    const timeString = now.toLocaleTimeString('zh-CN', { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
    
    if (sender === 'user') {
        messageDiv.innerHTML = `
            <div class="message-bubble">
                <div class="d-flex align-items-start">
                    <div class="avatar-container me-3">
                        <div class="avatar bg-success text-white rounded-circle d-flex align-items-center justify-content-center">
                            <i class="fas fa-user"></i>
                        </div>
                    </div>
                    <div class="flex-grow-1">
                        ${escapeHtml(content)}
                    </div>
                </div>
            </div>
            <div class="message-time">
                ${timeString}
            </div>
        `;
    } else {
        // AI助手消息
        let messageContent = content;
        
        // 如果有结构化的建议内容，进行格式化
        if (responseData && responseData.advice_content) {
            messageContent = formatAdviceContent(responseData.advice_content, responseData);
        }
        
        messageDiv.innerHTML = `
            <div class="message-bubble ${isError ? 'bg-danger text-white' : ''}">
                <div class="d-flex align-items-start">
                    <div class="avatar-container me-3">
                        <div class="avatar ${isError ? 'bg-danger' : 'bg-primary'} text-white rounded-circle d-flex align-items-center justify-content-center">
                            <i class="fas fa-robot"></i>
                        </div>
                    </div>
                    <div class="flex-grow-1">
                        ${messageContent}
                        ${responseData && responseData.disclaimer ? `
                            <div class="mt-3 p-3 bg-warning bg-opacity-10 border border-warning rounded">
                                <div class="d-flex align-items-start">
                                    <i class="fas fa-exclamation-triangle text-warning me-2 mt-1"></i>
                                    <small class="text-warning">
                                        <strong>重要提醒：</strong>${responseData.disclaimer}
                                    </small>
                                </div>
                            </div>
                        ` : ''}
                        ${responseData && responseData.advice_id ? `
                            <div class="mt-3 d-flex gap-2 flex-wrap">
                                <button type="button" class="btn btn-outline-primary btn-sm" onclick="trackAdvice('${responseData.advice_id}')">
                                    <i class="fas fa-bookmark"></i> 开始跟踪
                                </button>
                                <button type="button" class="btn btn-outline-info btn-sm" onclick="shareAdvice('${responseData.advice_id}')">
                                    <i class="fas fa-share"></i> 分享建议
                                </button>
                                <button type="button" class="btn btn-outline-success btn-sm" onclick="rateAdvice('${responseData.advice_id}')">
                                    <i class="fas fa-star"></i> 评价
                                </button>
                            </div>
                        ` : ''}
                    </div>
                </div>
            </div>
            <div class="message-time">
                ${timeString}
            </div>
        `;
    }
    
    messagesContainer.appendChild(messageDiv);
}

function formatAdviceContent(adviceContent, responseData = null) {
    // 如果建议内容是对象，进行结构化显示
    if (typeof adviceContent === 'object') {
        let formatted = '';
        
        // 建议标题
        if (adviceContent.title) {
            formatted += `
                <div class="advice-header mb-3">
                    <h6 class="text-primary mb-1">
                        <i class="fas fa-lightbulb"></i> ${escapeHtml(adviceContent.title)}
                    </h6>
                </div>
            `;
        }
        
        // 建议摘要
        if (adviceContent.summary) {
            formatted += `
                <div class="advice-summary mb-3 p-3 bg-light rounded">
                    <div class="d-flex align-items-start">
                        <i class="fas fa-info-circle text-info me-2 mt-1"></i>
                        <div>${escapeHtml(adviceContent.summary)}</div>
                    </div>
                </div>
            `;
        }
        
        // 具体步骤
        if (adviceContent.steps && Array.isArray(adviceContent.steps)) {
            formatted += `
                <div class="advice-steps mb-3">
                    <h6 class="text-success mb-2">
                        <i class="fas fa-list-ol"></i> 实施步骤
                    </h6>
                    <div class="steps-container">
            `;
            adviceContent.steps.forEach((step, index) => {
                formatted += `
                    <div class="step-item d-flex align-items-start mb-2 p-2 rounded bg-light">
                        <div class="step-number bg-success text-white rounded-circle d-flex align-items-center justify-content-center me-3" style="width: 24px; height: 24px; font-size: 0.8rem;">
                            ${index + 1}
                        </div>
                        <div class="flex-grow-1">${escapeHtml(step)}</div>
                    </div>
                `;
            });
            formatted += '</div></div>';
        }
        
        // 注意事项
        if (adviceContent.precautions && Array.isArray(adviceContent.precautions)) {
            formatted += `
                <div class="advice-precautions mb-3">
                    <h6 class="text-warning mb-2">
                        <i class="fas fa-exclamation-triangle"></i> 注意事项
                    </h6>
                    <ul class="list-unstyled">
            `;
            adviceContent.precautions.forEach(precaution => {
                formatted += `
                    <li class="d-flex align-items-start mb-1">
                        <i class="fas fa-exclamation-circle text-warning me-2 mt-1"></i>
                        <span>${escapeHtml(precaution)}</span>
                    </li>
                `;
            });
            formatted += '</ul></div>';
        }
        
        // 小贴士
        if (adviceContent.tips && Array.isArray(adviceContent.tips)) {
            formatted += `
                <div class="advice-tips mb-3">
                    <h6 class="text-info mb-2">
                        <i class="fas fa-lightbulb"></i> 实用小贴士
                    </h6>
                    <div class="tips-container">
            `;
            adviceContent.tips.forEach(tip => {
                formatted += `
                    <div class="tip-item d-flex align-items-start mb-2 p-2 rounded" style="background-color: #e3f2fd;">
                        <i class="fas fa-check-circle text-info me-2 mt-1"></i>
                        <span>${escapeHtml(tip)}</span>
                    </div>
                `;
            });
            formatted += '</div></div>';
        }
        
        // 相关资源
        if (adviceContent.resources && Array.isArray(adviceContent.resources)) {
            formatted += `
                <div class="advice-resources mb-3">
                    <h6 class="text-secondary mb-2">
                        <i class="fas fa-book"></i> 相关资源
                    </h6>
                    <div class="resources-container">
            `;
            adviceContent.resources.forEach(resource => {
                formatted += `
                    <div class="resource-item mb-1">
                        <a href="${resource.url || '#'}" class="text-decoration-none" target="_blank">
                            <i class="fas fa-external-link-alt me-1"></i>
                            ${escapeHtml(resource.title || resource)}
                        </a>
                    </div>
                `;
            });
            formatted += '</div></div>';
        }
        
        // 预期效果和时间
        if (adviceContent.expected_outcome || adviceContent.timeline) {
            formatted += `
                <div class="advice-outcome mb-3 p-3 border border-success rounded">
                    <h6 class="text-success mb-2">
                        <i class="fas fa-target"></i> 预期效果
                    </h6>
            `;
            if (adviceContent.expected_outcome) {
                formatted += `<p class="mb-2">${escapeHtml(adviceContent.expected_outcome)}</p>`;
            }
            if (adviceContent.timeline) {
                formatted += `
                    <small class="text-muted">
                        <i class="fas fa-clock"></i> 预计时间：${escapeHtml(adviceContent.timeline)}
                    </small>
                `;
            }
            formatted += '</div>';
        }
        
        return formatted;
    }
    
    return escapeHtml(adviceContent);
}

function showEmergencyAlert(responseData) {
    const alertDiv = document.createElement('div');
    alertDiv.className = 'alert alert-danger emergency-alert mt-3';
    alertDiv.innerHTML = `
        <h5 class="alert-heading">
            <i class="fas fa-exclamation-triangle"></i> 紧急情况提醒
        </h5>
        <p class="mb-2">${responseData.emergency_message || '检测到可能的紧急情况'}</p>
        <hr>
        <p class="mb-0">
            <strong>建议立即：</strong>
            <br>• 联系医生或拨打急救电话
            <br>• 前往最近的医院急诊科
            <br>• 如有疑问，请咨询专业医疗人员
        </p>
    `;
    
    const messagesContainer = document.getElementById('chatMessages');
    messagesContainer.appendChild(alertDiv);
}

function scrollToBottom() {
    const messagesContainer = document.getElementById('chatMessages');
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function clearChat() {
    if (!confirm('确定要清空当前对话吗？')) {
        return;
    }
    
    const messagesContainer = document.getElementById('chatMessages');
    const welcomeMessage = messagesContainer.querySelector('.message.assistant');
    
    // 保留欢迎消息，清除其他消息
    messagesContainer.innerHTML = '';
    if (welcomeMessage) {
        messagesContainer.appendChild(welcomeMessage);
    }
    
    // 生成新的会话ID
    currentSessionId = generateSessionId();
    
    showAlert('对话已清空', 'info');
}

async function switchChild() {
    try {
        // 加载儿童列表
        const response = await apiRequest(`/api/children?parent_id=${document.getElementById('parentId').value}`);
        const children = response.children || [];
        
        if (children.length === 0) {
            showAlert('您还没有儿童档案，请先创建', 'info');
            window.location.href = '/children';
            return;
        }
        
        // 显示儿童选择模态框
        displayChildrenSelection(children);
        
    } catch (error) {
        console.error('加载儿童列表失败:', error);
        showAlert('加载儿童列表失败', 'danger');
    }
}

function displayChildrenSelection(children) {
    const childrenList = document.getElementById('childrenList');
    
    let html = '<div class="list-group">';
    children.forEach(child => {
        const age = calculateAge(child.birth_date);
        const ageGroupClass = child.age_group === '0-6' ? 'info' : child.age_group === '6-12' ? 'success' : 'warning';
        
        html += `
            <a href="/chat?child_id=${child.id}" class="list-group-item list-group-item-action">
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <h6 class="mb-1">
                            <i class="fas fa-user"></i> ${child.name}
                        </h6>
                        <small class="text-muted">${age.display} - ${child.age_group_display}</small>
                    </div>
                    <span class="badge bg-${ageGroupClass}">${child.age_group}</span>
                </div>
            </a>
        `;
    });
    html += '</div>';
    
    childrenList.innerHTML = html;
    
    // 显示模态框
    const modal = new bootstrap.Modal(document.getElementById('childSelectModal'));
    modal.show();
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// 计算年龄的辅助函数
function calculateAge(birthDate) {
    const birth = new Date(birthDate);
    const today = new Date();
    
    let years = today.getFullYear() - birth.getFullYear();
    let months = today.getMonth() - birth.getMonth();
    
    if (months < 0) {
        years--;
        months += 12;
    }
    
    let ageDisplay = '';
    if (years > 0) {
        ageDisplay = `${years}岁`;
        if (months > 0) {
            ageDisplay += `${months}个月`;
        }
    } else {
        ageDisplay = `${months}个月`;
    }
    
    return {
        years: years,
        months: months,
        display: ageDisplay
    };
}

// 新增功能函数
function toggleQuickQuestions() {
    const quickQuestions = document.getElementById('quickQuestions');
    if (quickQuestions.style.display === 'none' || !quickQuestions.style.display) {
        quickQuestions.style.display = 'block';
    } else {
        quickQuestions.style.display = 'none';
    }
}

function insertQuickQuestion(question) {
    const messageInput = document.getElementById('messageInput');
    messageInput.value = question;
    messageInput.focus();
    
    // 隐藏快速问题
    document.getElementById('quickQuestions').style.display = 'none';
}

function showSampleQuestions() {
    toggleQuickQuestions();
}

function selectChildForChat() {
    switchChild();
}

function viewChildProgress() {
    const childId = document.getElementById('childId').value;
    if (childId) {
        window.location.href = `/progress?child_id=${childId}`;
    } else {
        showAlert('请先选择儿童档案', 'info');
    }
}

async function exportChatHistory() {
    try {
        const messages = document.querySelectorAll('.message');
        let chatHistory = '儿童健康成长AI助手 - 对话记录\n';
        chatHistory += '=' .repeat(50) + '\n\n';
        
        messages.forEach(message => {
            const isUser = message.classList.contains('user');
            const content = message.querySelector('.message-bubble').textContent.trim();
            const time = message.querySelector('.message-time').textContent.trim();
            
            chatHistory += `${isUser ? '家长' : 'AI助手'} (${time}):\n`;
            chatHistory += content + '\n\n';
        });
        
        // 创建下载链接
        const blob = new Blob([chatHistory], { type: 'text/plain;charset=utf-8' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `chat_history_${new Date().toISOString().split('T')[0]}.txt`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
        
        showAlert('对话记录已导出', 'success');
        
    } catch (error) {
        console.error('导出对话记录失败:', error);
        showAlert('导出失败，请重试', 'danger');
    }
}

async function trackAdvice(adviceId) {
    try {
        const response = await apiRequest(`/api/progress-tracking`, {
            method: 'POST',
            body: JSON.stringify({
                advice_id: adviceId,
                child_id: document.getElementById('childId').value,
                implementation_status: 'not_started'
            })
        });
        
        showAlert('建议已添加到进度跟踪', 'success');
        
    } catch (error) {
        console.error('添加进度跟踪失败:', error);
        showAlert('添加进度跟踪失败', 'danger');
    }
}

function shareAdvice(adviceId) {
    // 创建分享链接
    const shareUrl = `${window.location.origin}/advice/${adviceId}`;
    
    if (navigator.share) {
        navigator.share({
            title: '儿童健康建议',
            text: '分享一个有用的儿童健康建议',
            url: shareUrl
        }).catch(err => console.log('分享失败:', err));
    } else {
        // 复制到剪贴板
        navigator.clipboard.writeText(shareUrl).then(() => {
            showAlert('建议链接已复制到剪贴板', 'success');
        }).catch(() => {
            showAlert('复制失败，请手动复制链接', 'warning');
        });
    }
}

function rateAdvice(adviceId) {
    // 创建评分模态框
    const ratingModal = `
        <div class="modal fade" id="ratingModal" tabindex="-1">
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">
                            <i class="fas fa-star"></i> 为建议评分
                        </h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <p>请为这个建议的有用性评分：</p>
                        <div class="rating-stars text-center mb-3">
                            ${[1,2,3,4,5].map(i => `
                                <i class="fas fa-star rating-star" data-rating="${i}" style="font-size: 2rem; color: #ddd; cursor: pointer; margin: 0 0.2rem;"></i>
                            `).join('')}
                        </div>
                        <textarea class="form-control" id="ratingComment" placeholder="请分享您的使用体验（可选）" rows="3"></textarea>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">取消</button>
                        <button type="button" class="btn btn-primary" onclick="submitRating('${adviceId}')">提交评分</button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // 移除现有模态框
    const existingModal = document.getElementById('ratingModal');
    if (existingModal) {
        existingModal.remove();
    }
    
    // 添加新模态框
    document.body.insertAdjacentHTML('beforeend', ratingModal);
    
    // 绑定星级评分事件
    const stars = document.querySelectorAll('.rating-star');
    stars.forEach(star => {
        star.addEventListener('click', function() {
            const rating = parseInt(this.dataset.rating);
            stars.forEach((s, index) => {
                if (index < rating) {
                    s.style.color = '#ffc107';
                } else {
                    s.style.color = '#ddd';
                }
            });
            this.parentElement.dataset.selectedRating = rating;
        });
        
        star.addEventListener('mouseover', function() {
            const rating = parseInt(this.dataset.rating);
            stars.forEach((s, index) => {
                if (index < rating) {
                    s.style.color = '#ffc107';
                } else {
                    s.style.color = '#ddd';
                }
            });
        });
    });
    
    // 显示模态框
    const modal = new bootstrap.Modal(document.getElementById('ratingModal'));
    modal.show();
}

async function submitRating(adviceId) {
    try {
        const ratingContainer = document.querySelector('.rating-stars');
        const selectedRating = ratingContainer.dataset.selectedRating;
        const comment = document.getElementById('ratingComment').value;
        
        if (!selectedRating) {
            showAlert('请选择评分', 'warning');
            return;
        }
        
        const response = await apiRequest(`/api/advice/${adviceId}/rating`, {
            method: 'POST',
            body: JSON.stringify({
                rating: parseInt(selectedRating),
                comment: comment
            })
        });
        
        showAlert('感谢您的评分！', 'success');
        
        // 关闭模态框
        const modal = bootstrap.Modal.getInstance(document.getElementById('ratingModal'));
        modal.hide();
        
    } catch (error) {
        console.error('提交评分失败:', error);
        showAlert('提交评分失败', 'danger');
    }
}

function showTypingIndicator() {
    const messagesContainer = document.getElementById('chatMessages');
    const typingDiv = document.createElement('div');
    typingDiv.className = 'typing-indicator';
    typingDiv.id = 'typingIndicator';
    typingDiv.innerHTML = `
        <div class="d-flex align-items-center">
            <div class="avatar-container me-3">
                <div class="avatar bg-primary text-white rounded-circle d-flex align-items-center justify-content-center">
                    <i class="fas fa-robot"></i>
                </div>
            </div>
            <div class="typing-dots">
                <span></span>
                <span></span>
                <span></span>
            </div>
            <span class="ms-2 text-muted">AI助手正在思考...</span>
        </div>
    `;
    
    messagesContainer.appendChild(typingDiv);
    scrollToBottom();
}

function hideTypingIndicator() {
    const typingIndicator = document.getElementById('typingIndicator');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}

// 更新发送消息函数以包含打字指示器
const originalHandleSendMessage = handleSendMessage;
handleSendMessage = async function(event) {
    event.preventDefault();
    
    const form = event.target;
    const messageInput = document.getElementById('messageInput');
    const sendButton = document.getElementById('sendButton');
    const childId = document.getElementById('childId').value;
    const parentId = document.getElementById('parentId').value;
    
    const message = messageInput.value.trim();
    if (!message) return;
    
    // 显示用户消息
    addMessage(message, 'user');
    
    // 清空输入框
    messageInput.value = '';
    
    // 显示打字指示器
    showTypingIndicator();
    
    // 显示加载状态
    const originalContent = showLoading(sendButton);
    
    try {
        // 构建请求数据
        const requestData = {
            message: message,
            parent_id: parentId,
            session_id: currentSessionId
        };
        
        if (childId) {
            requestData.child_id = childId;
        }
        
        // 发送请求
        const response = await apiRequest('/api/chat', {
            method: 'POST',
            body: JSON.stringify(requestData)
        });
        
        // 隐藏打字指示器
        hideTypingIndicator();
        
        // 显示AI回复
        addMessage(response.response, 'assistant', response);
        
        // 如果是紧急情况，显示特殊提醒
        if (response.is_emergency) {
            showEmergencyAlert(response);
        }
        
    } catch (error) {
        console.error('发送消息失败:', error);
        hideTypingIndicator();
        addMessage('抱歉，我暂时无法回复您的消息。请稍后重试。', 'assistant', null, true);
        showAlert(error.message || '发送消息失败，请重试', 'danger');
    } finally {
        hideLoading(sendButton, originalContent);
        scrollToBottom();
    }
};

// 导出函数供全局使用
window.switchChild = switchChild;
window.clearChat = clearChat;
window.toggleQuickQuestions = toggleQuickQuestions;
window.insertQuickQuestion = insertQuickQuestion;
window.showSampleQuestions = showSampleQuestions;
window.selectChildForChat = selectChildForChat;
window.viewChildProgress = viewChildProgress;
window.exportChatHistory = exportChatHistory;
window.trackAdvice = trackAdvice;
window.shareAdvice = shareAdvice;
window.rateAdvice = rateAdvice;
window.submitRating = submitRating;