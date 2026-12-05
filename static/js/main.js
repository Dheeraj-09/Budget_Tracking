document.getElementById('expenseForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    
    try {
        const response = await fetch('/add_expense', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.notifications && data.notifications.length > 0) {
            data.notifications.forEach(message => showNotification(message));
        }
        
        // Clear form
        e.target.reset();
        document.getElementById('date').valueAsDate = new Date();
        
        // Reload page after short delay
        setTimeout(() => location.reload(), 1000);
    } catch (error) {
        showNotification('Error adding expense. Please try again.', 'error');
    }
});

document.getElementById('goalForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    
    try {
        await fetch('/add_goal', {
            method: 'POST',
            body: formData
        });
        
        // Clear form
        e.target.reset();
        
        showNotification('Budget goal set successfully!', 'success');
        setTimeout(() => location.reload(), 1000);
    } catch (error) {
        showNotification('Error setting goal. Please try again.', 'error');
    }
});

function showNotification(message, type = 'warning') {
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    notification.style.display = 'block';
    
    // Add animation
    notification.style.animation = 'slideIn 0.3s ease-out';
    
    setTimeout(() => {
        notification.style.animation = 'slideIn 0.3s ease-out reverse';
        setTimeout(() => {
            notification.remove();
        }, 300);
    }, 5000);
}

// Request notification permission
if (Notification.permission !== 'granted') {
    Notification.requestPermission();
}

// Add smooth scrolling
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        document.querySelector(this.getAttribute('href')).scrollIntoView({
            behavior: 'smooth'
        });
    });
});

// Add responsive chart resizing
window.addEventListener('resize', () => {
    const pieChart = document.getElementById('pie-chart');
    const lineChart = document.getElementById('line-chart');
    
    if (pieChart) Plotly.Plots.resize(pieChart);
    if (lineChart) Plotly.Plots.resize(lineChart);
}); 