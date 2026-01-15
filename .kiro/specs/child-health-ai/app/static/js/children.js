// 儿童档案管理JavaScript文件

// 使用全局应用对象
const { showAlert, showLoading, hideLoading, calculateAge, getAgeGroup, getAgeGroupDisplay, getDevelopmentStage, apiRequest, currentParentId } = window.ChildHealthApp;

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    initChildrenPage();
});

function initChildrenPage() {
    // 绑定表单事件
    bindFormEvents();
    
    // 绑定日期变化事件
    bindDateChangeEvents();
    
    // 加载儿童列表
    loadChildren();
}

function bindFormEvents() {
    // 添加儿童表单提交
    const addForm = document.getElementById('addChildForm');
    if (addForm) {
        addForm.addEventListener('submit', handleAddChild);
    }
    
    // 编辑儿童表单提交
    const editForm = document.getElementById('editChildForm');
    if (editForm) {
        editForm.addEventListener('submit', handleEditChild);
    }
}

function bindDateChangeEvents() {
    // 添加表单的日期变化
    const birthDateInput = document.getElementById('childBirthDate');
    if (birthDateInput) {
        birthDateInput.addEventListener('change', function() {
            updateAgeDisplay(this.value, 'currentAge');
        });
    }
    
    // 编辑表单的日期变化
    const editBirthDateInput = document.getElementById('editChildBirthDate');
    if (editBirthDateInput) {
        editBirthDateInput.addEventListener('change', function() {
            updateAgeDisplay(this.value, 'editCurrentAge');
        });
    }
}

function updateAgeDisplay(birthDate, targetElementId) {
    const targetElement = document.getElementById(targetElementId);
    if (!targetElement || !birthDate) return;
    
    try {
        const age = calculateAge(birthDate);
        const ageGroup = getAgeGroup(age.totalMonths);
        const developmentStage = getDevelopmentStage(age.totalMonths);
        
        targetElement.innerHTML = `
            <div class="fw-bold">${age.display}</div>
            <small class="text-muted">
                ${getAgeGroupDisplay(ageGroup)} - ${developmentStage}
            </small>
        `;
    } catch (error) {
        targetElement.innerHTML = '<span class="text-danger">日期格式错误</span>';
    }
}

async function loadChildren() {
    try {
        const response = await apiRequest(`/api/children?parent_id=${currentParentId}`);
        displayChildren(response.children || []);
    } catch (error) {
        console.error('加载儿童列表失败:', error);
        showAlert('加载儿童列表失败，请刷新页面重试', 'danger');
    }
}

function displayChildren(children) {
    // 如果页面上已经有儿童卡片，说明是服务端渲染的，不需要重新渲染
    const existingCards = document.querySelectorAll('.child-card');
    if (existingCards.length > 0) {
        return;
    }
    
    const container = document.querySelector('.row');
    if (!container) return;
    
    if (children.length === 0) {
        container.innerHTML = `
            <div class="col-12">
                <div class="text-center py-5">
                    <i class="fas fa-baby fa-3x text-muted mb-3"></i>
                    <h4 class="text-muted">还没有儿童档案</h4>
                    <p class="text-muted">点击上方按钮添加第一个儿童档案</p>
                    <button type="button" class="btn btn-primary" data-bs-toggle="modal" data-bs-target="#addChildModal">
                        <i class="fas fa-plus"></i> 添加儿童档案
                    </button>
                </div>
            </div>
        `;
        return;
    }
    
    // 渲染儿童卡片
    const cardsHtml = children.map(child => createChildCard(child)).join('');
    container.innerHTML = cardsHtml;
}

function createChildCard(child) {
    const age = calculateAge(child.birth_date);
    const ageGroupClass = child.age_group === '0-6' ? 'info' : child.age_group === '6-12' ? 'success' : 'warning';
    const genderIcon = child.gender === 'male' ? 'mars' : 'venus';
    const genderColor = child.gender === 'male' ? 'primary' : 'danger';
    const genderText = child.gender === 'male' ? '男孩' : '女孩';
    const ageIcon = child.age_group === '0-6' ? 'baby' : child.age_group === '6-12' ? 'child' : 'user-graduate';
    
    return `
        <div class="col-md-6 col-lg-4 mb-4">
            <div class="card child-card h-100" data-child-id="${child.id}">
                <div class="card-header bg-${ageGroupClass}">
                    <div class="d-flex justify-content-between align-items-center">
                        <h5 class="card-title mb-0 text-white">
                            <i class="fas fa-${ageIcon}"></i>
                            ${child.name}
                        </h5>
                        <div class="dropdown">
                            <button class="btn btn-sm btn-outline-light" type="button" data-bs-toggle="dropdown">
                                <i class="fas fa-ellipsis-v"></i>
                            </button>
                            <ul class="dropdown-menu">
                                <li><a class="dropdown-item" href="#" onclick="editChild('${child.id}')">
                                    <i class="fas fa-edit"></i> 编辑
                                </a></li>
                                <li><a class="dropdown-item" href="#" onclick="viewProgress('${child.id}')">
                                    <i class="fas fa-chart-line"></i> 查看进度
                                </a></li>
                                <li><hr class="dropdown-divider"></li>
                                <li><a class="dropdown-item text-danger" href="#" onclick="deleteChild('${child.id}')">
                                    <i class="fas fa-trash"></i> 删除
                                </a></li>
                            </ul>
                        </div>
                    </div>
                </div>
                <div class="card-body">
                    <div class="row mb-3">
                        <div class="col-6">
                            <small class="text-muted">年龄</small>
                            <div class="fw-bold">${age.display}</div>
                        </div>
                        <div class="col-6">
                            <small class="text-muted">性别</small>
                            <div class="fw-bold">
                                <i class="fas fa-${genderIcon} text-${genderColor}"></i>
                                ${genderText}
                            </div>
                        </div>
                    </div>
                    
                    <div class="mb-3">
                        <small class="text-muted">年龄段</small>
                        <div>
                            <span class="badge bg-${ageGroupClass}">
                                ${getAgeGroupDisplay(child.age_group)}
                            </span>
                        </div>
                    </div>

                    <div class="mb-3">
                        <small class="text-muted">发展阶段</small>
                        <div class="fw-bold">${getDevelopmentStage(age.totalMonths)}</div>
                    </div>

                    <div class="d-grid gap-2">
                        <button type="button" class="btn btn-outline-primary btn-sm" onclick="startChat('${child.id}')">
                            <i class="fas fa-comments"></i> 开始咨询
                        </button>
                    </div>
                </div>
                <div class="card-footer text-muted">
                    <small>
                        <i class="fas fa-clock"></i> 
                        创建于 ${new Date(child.created_at).toLocaleDateString('zh-CN')}
                    </small>
                </div>
            </div>
        </div>
    `;
}

async function handleAddChild(event) {
    event.preventDefault();
    
    const form = event.target;
    const submitBtn = form.querySelector('button[type="submit"]');
    const originalContent = showLoading(submitBtn);
    
    try {
        const formData = new FormData(form);
        const childData = {
            name: formData.get('name'),
            gender: formData.get('gender'),
            birth_date: formData.get('birth_date'),
            special_conditions: formData.get('special_conditions') || null,
            parent_id: currentParentId
        };
        
        // 客户端验证
        if (!childData.name || !childData.gender || !childData.birth_date) {
            throw new Error('请填写所有必需字段');
        }
        
        const response = await apiRequest('/api/children', {
            method: 'POST',
            body: JSON.stringify(childData)
        });
        
        showAlert('儿童档案创建成功！', 'success');
        
        // 关闭模态框
        const modal = bootstrap.Modal.getInstance(document.getElementById('addChildModal'));
        modal.hide();
        
        // 重置表单
        form.reset();
        document.getElementById('currentAge').innerHTML = '请选择出生日期';
        
        // 重新加载列表
        setTimeout(() => {
            window.location.reload();
        }, 1000);
        
    } catch (error) {
        console.error('创建儿童档案失败:', error);
        showAlert(error.message || '创建儿童档案失败，请重试', 'danger');
    } finally {
        hideLoading(submitBtn, originalContent);
    }
}

async function handleEditChild(event) {
    event.preventDefault();
    
    const form = event.target;
    const submitBtn = form.querySelector('button[type="submit"]');
    const originalContent = showLoading(submitBtn);
    
    try {
        const formData = new FormData(form);
        const childId = formData.get('child_id');
        const childData = {
            name: formData.get('name'),
            gender: formData.get('gender'),
            birth_date: formData.get('birth_date'),
            special_conditions: formData.get('special_conditions') || null
        };
        
        // 客户端验证
        if (!childData.name || !childData.gender || !childData.birth_date) {
            throw new Error('请填写所有必需字段');
        }
        
        const response = await apiRequest(`/api/children/${childId}`, {
            method: 'PUT',
            body: JSON.stringify(childData)
        });
        
        showAlert('儿童档案更新成功！', 'success');
        
        // 关闭模态框
        const modal = bootstrap.Modal.getInstance(document.getElementById('editChildModal'));
        modal.hide();
        
        // 重新加载列表
        setTimeout(() => {
            window.location.reload();
        }, 1000);
        
    } catch (error) {
        console.error('更新儿童档案失败:', error);
        showAlert(error.message || '更新儿童档案失败，请重试', 'danger');
    } finally {
        hideLoading(submitBtn, originalContent);
    }
}

async function editChild(childId) {
    try {
        const response = await apiRequest(`/api/children/${childId}`);
        const child = response.child;
        
        // 填充编辑表单
        document.getElementById('editChildId').value = child.id;
        document.getElementById('editChildName').value = child.name;
        document.getElementById('editChildGender').value = child.gender;
        document.getElementById('editChildBirthDate').value = child.birth_date;
        document.getElementById('editSpecialConditions').value = child.special_conditions || '';
        
        // 更新年龄显示
        updateAgeDisplay(child.birth_date, 'editCurrentAge');
        
        // 显示编辑模态框
        const modal = new bootstrap.Modal(document.getElementById('editChildModal'));
        modal.show();
        
    } catch (error) {
        console.error('获取儿童信息失败:', error);
        showAlert('获取儿童信息失败，请重试', 'danger');
    }
}

async function deleteChild(childId) {
    if (!confirm('确定要删除这个儿童档案吗？此操作不可恢复。')) {
        return;
    }
    
    try {
        await apiRequest(`/api/children/${childId}`, {
            method: 'DELETE'
        });
        
        showAlert('儿童档案已删除', 'info');
        
        // 重新加载列表
        setTimeout(() => {
            window.location.reload();
        }, 1000);
        
    } catch (error) {
        console.error('删除儿童档案失败:', error);
        showAlert('删除儿童档案失败，请重试', 'danger');
    }
}

function startChat(childId) {
    // 跳转到聊天页面，并传递儿童ID
    window.location.href = `/chat?child_id=${childId}`;
}

function viewProgress(childId) {
    // 跳转到进度跟踪页面
    window.location.href = `/progress?child_id=${childId}`;
}

// 导出函数供全局使用
window.editChild = editChild;
window.deleteChild = deleteChild;
window.startChat = startChat;
window.viewProgress = viewProgress;