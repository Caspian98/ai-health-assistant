// 进度跟踪功能JavaScript文件

// 使用全局应用对象
const { showAlert, showLoading, hideLoading, apiRequest } = window.ChildHealthApp;

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    initProgressPage();
});

function initProgressPage() {
    // 绑定事件
    bindProgressEvents();
    
    // 初始化过滤器
    initStatusFilter();
}

function bindProgressEvents() {
    // 完成建议表单提交
    const completeForm = document.getElementById('completeAdviceForm');
    if (completeForm) {
        completeForm.addEventListener('submit', handleCompleteAdvice);
    }
    
    // 反馈表单提交
    const feedbackForm = document.getElementById('feedbackForm');
    if (feedbackForm) {
        feedbackForm.addEventListener('submit', handleUpdateFeedback);
    }
    
    // 状态过滤器
    const statusFilters = document.querySelectorAll('input[name="statusFilter"]');
    statusFilters.forEach(filter => {
        filter.addEventListener('change', handleStatusFilter);
    });
}

function initStatusFilter() {
    // 默认显示所有项目
    handleStatusFilter();
}

function handleStatusFilter() {
    const selectedStatus = document.querySelector('input[name="statusFilter"]:checked').value;
    const progressItems = document.querySelectorAll('.progress-item');
    
    progressItems.forEach(item => {
        const itemStatus = item.getAttribute('data-status');
        
        if (selectedStatus === 'all' || selectedStatus === itemStatus) {
            item.style.display = 'block';
        } else {
            item.style.display = 'none';
        }
    });
    
    // 更新显示的项目数量
    updateFilterCounts();
}

function updateFilterCounts() {
    const allItems = document.querySelectorAll('.progress-item');
    const visibleItems = document.querySelectorAll('.progress-item[style="display: block"], .progress-item:not([style])');
    
    // 这里可以添加显示过滤结果数量的逻辑
    console.log(`显示 ${visibleItems.length} / ${allItems.length} 项`);
}

async function updateStatus(adviceId, newStatus) {
    try {
        const response = await apiRequest(`/api/progress-tracking/${adviceId}`, {
            method: 'PUT',
            body: JSON.stringify({
                implementation_status: newStatus
            })
        });
        
        showAlert('状态更新成功', 'success');
        
        // 重新加载页面以更新显示
        setTimeout(() => {
            window.location.reload();
        }, 1000);
        
    } catch (error) {
        console.error('更新状态失败:', error);
        showAlert(error.message || '更新状态失败，请重试', 'danger');
    }
}

function completeAdvice(adviceId) {
    // 设置模态框中的建议ID
    document.getElementById('completeAdviceId').value = adviceId;
    
    // 重置表单
    const form = document.getElementById('completeAdviceForm');
    form.reset();
    
    // 显示模态框
    const modal = new bootstrap.Modal(document.getElementById('completeAdviceModal'));
    modal.show();
}

async function handleCompleteAdvice(event) {
    event.preventDefault();
    
    const form = event.target;
    const submitBtn = form.querySelector('button[type="submit"]');
    const originalContent = showLoading(submitBtn);
    
    try {
        const formData = new FormData(form);
        const adviceId = formData.get('advice_id') || document.getElementById('completeAdviceId').value;
        
        const updateData = {
            implementation_status: 'completed',
            effectiveness_rating: parseInt(formData.get('effectiveness_rating')),
            parent_feedback: formData.get('parent_feedback') || null
        };
        
        // 验证评分
        if (!updateData.effectiveness_rating || updateData.effectiveness_rating < 1 || updateData.effectiveness_rating > 5) {
            throw new Error('请选择效果评分');
        }
        
        const response = await apiRequest(`/api/progress-tracking/${adviceId}`, {
            method: 'PUT',
            body: JSON.stringify(updateData)
        });
        
        showAlert('建议已标记为完成！', 'success');
        
        // 关闭模态框
        const modal = bootstrap.Modal.getInstance(document.getElementById('completeAdviceModal'));
        modal.hide();
        
        // 重新加载页面
        setTimeout(() => {
            window.location.reload();
        }, 1000);
        
    } catch (error) {
        console.error('完成建议失败:', error);
        showAlert(error.message || '操作失败，请重试', 'danger');
    } finally {
        hideLoading(submitBtn, originalContent);
    }
}

async function provideFeedback(adviceId) {
    try {
        // 获取当前的反馈信息
        const response = await apiRequest(`/api/progress-tracking/${adviceId}`);
        const progressData = response.progress;
        
        // 设置模态框中的建议ID
        document.getElementById('feedbackAdviceId').value = adviceId;
        
        // 填充现有数据
        if (progressData.effectiveness_rating) {
            const ratingInput = document.querySelector(`input[name="effectiveness_rating"][value="${progressData.effectiveness_rating}"]`);
            if (ratingInput) {
                ratingInput.checked = true;
            }
        }
        
        if (progressData.parent_feedback) {
            document.getElementById('updateParentFeedback').value = progressData.parent_feedback;
        }
        
        // 显示模态框
        const modal = new bootstrap.Modal(document.getElementById('feedbackModal'));
        modal.show();
        
    } catch (error) {
        console.error('获取反馈信息失败:', error);
        showAlert('获取反馈信息失败', 'danger');
    }
}

async function handleUpdateFeedback(event) {
    event.preventDefault();
    
    const form = event.target;
    const submitBtn = form.querySelector('button[type="submit"]');
    const originalContent = showLoading(submitBtn);
    
    try {
        const formData = new FormData(form);
        const adviceId = document.getElementById('feedbackAdviceId').value;
        
        const updateData = {
            parent_feedback: formData.get('parent_feedback') || null
        };
        
        // 如果有新的评分，也更新评分
        const rating = formData.get('effectiveness_rating');
        if (rating) {
            updateData.effectiveness_rating = parseInt(rating);
        }
        
        const response = await apiRequest(`/api/progress-tracking/${adviceId}`, {
            method: 'PUT',
            body: JSON.stringify(updateData)
        });
        
        showAlert('反馈更新成功！', 'success');
        
        // 关闭模态框
        const modal = bootstrap.Modal.getInstance(document.getElementById('feedbackModal'));
        modal.hide();
        
        // 重新加载页面
        setTimeout(() => {
            window.location.reload();
        }, 1000);
        
    } catch (error) {
        console.error('更新反馈失败:', error);
        showAlert(error.message || '更新反馈失败，请重试', 'danger');
    } finally {
        hideLoading(submitBtn, originalContent);
    }
}

async function viewAdviceDetail(adviceId) {
    try {
        const response = await apiRequest(`/api/progress-tracking/${adviceId}`);
        const progressData = response.progress;
        
        // 创建详情模态框内容
        const detailHtml = `
            <div class="modal fade" id="adviceDetailModal" tabindex="-1">
                <div class="modal-dialog modal-lg">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">
                                <i class="fas fa-eye"></i> 建议详情
                            </h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            <div class="mb-3">
                                <h6>建议内容：</h6>
                                <div class="p-3 bg-light rounded">
                                    ${progressData.advice_content || '暂无详细内容'}
                                </div>
                            </div>
                            
                            <div class="row mb-3">
                                <div class="col-md-6">
                                    <h6>实施状态：</h6>
                                    <span class="progress-status ${progressData.implementation_status}">
                                        ${getStatusText(progressData.implementation_status)}
                                    </span>
                                </div>
                                <div class="col-md-6">
                                    ${progressData.effectiveness_rating ? `
                                        <h6>效果评分：</h6>
                                        <div>
                                            ${generateStarRating(progressData.effectiveness_rating)}
                                            (${progressData.effectiveness_rating}/5)
                                        </div>
                                    ` : ''}
                                </div>
                            </div>
                            
                            ${progressData.parent_feedback ? `
                                <div class="mb-3">
                                    <h6>家长反馈：</h6>
                                    <div class="p-3 bg-light rounded">
                                        ${progressData.parent_feedback}
                                    </div>
                                </div>
                            ` : ''}
                            
                            <div class="row">
                                <div class="col-md-6">
                                    <small class="text-muted">创建时间：</small>
                                    <div>${new Date(progressData.created_at).toLocaleString('zh-CN')}</div>
                                </div>
                                <div class="col-md-6">
                                    <small class="text-muted">最后更新：</small>
                                    <div>${new Date(progressData.updated_at).toLocaleString('zh-CN')}</div>
                                </div>
                            </div>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">关闭</button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        // 移除现有的详情模态框
        const existingModal = document.getElementById('adviceDetailModal');
        if (existingModal) {
            existingModal.remove();
        }
        
        // 添加新的模态框
        document.body.insertAdjacentHTML('beforeend', detailHtml);
        
        // 显示模态框
        const modal = new bootstrap.Modal(document.getElementById('adviceDetailModal'));
        modal.show();
        
        // 模态框关闭后移除DOM元素
        modal._element.addEventListener('hidden.bs.modal', function() {
            this.remove();
        });
        
    } catch (error) {
        console.error('获取建议详情失败:', error);
        showAlert('获取建议详情失败', 'danger');
    }
}

function getStatusText(status) {
    const statusTexts = {
        'not_started': '未开始',
        'in_progress': '进行中',
        'completed': '已完成',
        'abandoned': '已放弃'
    };
    return statusTexts[status] || status;
}

function generateStarRating(rating) {
    let stars = '';
    for (let i = 1; i <= 5; i++) {
        if (i <= rating) {
            stars += '<i class="fas fa-star text-warning"></i>';
        } else {
            stars += '<i class="fas fa-star text-muted"></i>';
        }
    }
    return stars;
}

async function switchChild() {
    try {
        // 加载儿童列表
        const parentId = new URLSearchParams(window.location.search).get('parent_id') || 'default_parent';
        const response = await apiRequest(`/api/children?parent_id=${parentId}`);
        const children = response.children || [];
        
        if (children.length === 0) {
            showAlert('您还没有儿童档案，请先创建', 'info');
            window.location.href = '/children';
            return;
        }
        
        // 创建儿童选择界面
        let html = '<div class="list-group">';
        children.forEach(child => {
            const age = calculateAge(child.birth_date);
            const ageGroupClass = child.age_group === '0-6' ? 'info' : child.age_group === '6-12' ? 'success' : 'warning';
            
            html += `
                <a href="/progress?child_id=${child.id}" class="list-group-item list-group-item-action">
                    <div class="d-flex justify-content-between align-items-center">
                        <div>
                            <h6 class="mb-1">
                                <i class="fas fa-user"></i> ${child.name}
                            </h6>
                            <small class="text-muted">${age.display}</small>
                        </div>
                        <span class="badge bg-${ageGroupClass}">${child.age_group}</span>
                    </div>
                </a>
            `;
        });
        html += '</div>';
        
        // 显示选择对话框
        const result = confirm('选择要查看进度的儿童档案');
        if (result) {
            // 这里可以实现更复杂的选择界面
            // 暂时跳转到儿童列表页面
            window.location.href = '/children';
        }
        
    } catch (error) {
        console.error('加载儿童列表失败:', error);
        showAlert('加载儿童列表失败', 'danger');
    }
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

// 导出函数供全局使用
window.updateStatus = updateStatus;
window.completeAdvice = completeAdvice;
window.provideFeedback = provideFeedback;
window.viewAdviceDetail = viewAdviceDetail;
window.switchChild = switchChild;