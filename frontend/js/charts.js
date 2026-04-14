/**
 * Chart.js Visualizations
 * =======================
 * Risk gauge chart and other interactive visualizations.
 */

let riskGaugeChart = null;

/**
 * Create a doughnut-based risk gauge chart
 */
function createRiskGauge(score, level) {
    const ctx = document.getElementById('risk-gauge-chart');
    if (!ctx) return;

    // Destroy existing chart
    if (riskGaugeChart) {
        riskGaugeChart.destroy();
    }

    const color = getRiskColor(level);
    const remaining = 100 - score;

    riskGaugeChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Risk Score', 'Remaining'],
            datasets: [{
                data: [score, remaining],
                backgroundColor: [
                    color,
                    'rgba(71, 85, 105, 0.2)',
                ],
                borderColor: [
                    color,
                    'rgba(71, 85, 105, 0.1)',
                ],
                borderWidth: 2,
                circumference: 270,
                rotation: 225,
            }],
        },
        options: {
            responsive: true,
            cutout: '78%',
            plugins: {
                legend: { display: false },
                tooltip: { enabled: false },
            },
            animation: {
                animateRotate: true,
                duration: 1200,
                easing: 'easeInOutQuart',
            },
        },
        plugins: [{
            id: 'centerText',
            afterDraw(chart) {
                const { width, height, ctx: context } = chart;
                context.save();

                // Score number
                context.font = 'bold 36px Inter, sans-serif';
                context.fillStyle = color;
                context.textAlign = 'center';
                context.textBaseline = 'middle';
                context.fillText(score.toFixed(1), width / 2, height / 2 - 8);

                // Label
                context.font = '500 14px Inter, sans-serif';
                context.fillStyle = '#94a3b8';
                context.fillText('/ 100', width / 2, height / 2 + 22);

                context.restore();
            },
        }],
    });
}
