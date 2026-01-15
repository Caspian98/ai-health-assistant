// 儿童健康成长AI助手主要JavaScript文件

// 全局变量
let currentParentId = 'default_parent'; // 在实际应用中应该从用户认证获取

// 工具函数
function showAlert(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const container = document.querySelector('main .container');
    container.insertBefore(alertDiv, container.firstChild);
    
    // 自动消失
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}

function showLoading(element) {
    const originalContent = element.innerHTML;
    element.innerHTML = '<span class="loading-spinner"></span> 处理中...';
    element.disabled = true;
    return originalContent;
}

function hideLoading(element, originalContent) {
    element.innerHTML = originalContent;
    element.disabled = false;
}

// 年龄计算函数
function calculateAge(birthDate) {
    const birth = new Date(birthDate);
    const today = new Date();
    
    let years = today.getFullYear() - birth.getFullYear();
    let months = today.getMonth() - birth.getMonth();
    
    if (months < 0) {
        years--;
        months += 12;
    }
    
    const totalMonths = years * 12 + months;
    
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
        totalMonths: totalMonths,
        display: ageDisplay
    };
}

// 年龄段判断函数
function getAgeGroup(totalMonths) {
    if (totalMonths < 73) {
        return '0-6';
    } else if (totalMonths < 145) {
        return '6-12';
    } else {
        return '12-18';
    }
}

// 年龄段显示名称
function getAgeGroupDisplay(ageGroup) {
    const displays = {
        '0-6': '早期发展期 (0-6岁)',
        '6-12': '学龄期 (6-12岁)',
        '12-18': '青春期 (12-18岁)'
    };
    return displays[ageGroup] || ageGroup;
}

// 发展阶段判断
function getDevelopmentStage(totalMonths) {
    if (totalMonths <= 12) {
        return '婴儿期';
    } else if (totalMonths <= 36) {
        return '幼儿期';
    } else if (totalMonths <= 72) {
        return '学龄前期';
    } else if (totalMonths <= 144) {
        return '学龄期';
    } else {
        return '青春期';
    }
}

// API请求封装
async function apiRequest(url, options = {}) {
    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json',
        },
    };
    
    const finalOptions = { ...defaultOptions, ...options };
    
    try {
        const response = await fetch(url, finalOptions);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || `HTTP error! status: ${response.status}`);
        }
        
        return data;
    } catch (error) {
        console.error('API request failed:', error);
        throw error;
    }
}

// 格式化日期
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit'
    });
}

// 格式化时间
function formatDateTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// 初始化工具提示
function initTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// 初始化弹出框
function initPopovers() {
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
}

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    initTooltips();
    initPopovers();
    
    // 初始化所有日期输入的最大值为今天
    const dateInputs = document.querySelectorAll('input[type="date"]');
    const today = new Date().toISOString().split('T')[0];
    dateInputs.forEach(input => {
        if (!input.max) {
            input.max = today;
        }
    });
});

// 错误处理
window.addEventListener('error', function(e) {
    console.error('Global error:', e.error);
    showAlert('发生了一个错误，请刷新页面重试', 'danger');
});

// 未处理的Promise拒绝
window.addEventListener('unhandledrejection', function(e) {
    console.error('Unhandled promise rejection:', e.reason);
    showAlert('网络请求失败，请检查网络连接', 'warning');
});

// 导出常用函数供其他脚本使用
window.ChildHealthApp = {
    showAlert,
    showLoading,
    hideLoading,
    calculateAge,
    getAgeGroup,
    getAgeGroupDisplay,
    getDevelopmentStage,
    apiRequest,
    formatDate,
    formatDateTime,
    currentParentId
};