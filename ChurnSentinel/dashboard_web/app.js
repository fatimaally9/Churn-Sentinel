// Clean monochrome charts
Chart.defaults.font.family = "'Inter', sans-serif";
Chart.defaults.color = '#6B7280';
Chart.defaults.scale.grid.color = '#F3F4F6';

const ctxDonut = document.getElementById('donutChart').getContext('2d');
new Chart(ctxDonut, {
    type: 'doughnut',
    data: {
        labels: ['Loyal', 'At Risk', 'Champions', 'Lost'],
        datasets: [{
            data: [31, 28, 23, 18],
            backgroundColor: [
                '#000000', // Black
                '#4B5563', // Dark Gray
                '#9CA3AF', // Med Gray
                '#E5E7EB'  // Light Gray
            ],
            borderWidth: 2,
            borderColor: '#FFFFFF',
            hoverOffset: 4
        }]
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: '75%',
        plugins: {
            legend: { display: false }
        }
    }
});

// Simple tab navigation
document.querySelectorAll('.nav-item').forEach(item => {
    item.addEventListener('click', (e) => {
        if(!item.hasAttribute('data-tab')) return;
        e.preventDefault();
        
        document.querySelectorAll('.nav-item').forEach(nav => nav.classList.remove('active'));
        document.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
        
        item.classList.add('active');
        const tabId = item.getAttribute('data-tab');
        document.getElementById('tab-' + tabId).classList.add('active');
        
        document.getElementById('current-page').innerText = item.innerText.trim();
    });
});
