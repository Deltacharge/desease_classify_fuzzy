/**
 * Main Application Logic
 * ======================
 * Handles symptom input, prediction, result display, and visualizations.
 */

// ─── Initialization ────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    // Set user info in navbar
    const user = getUser();
    if (user) {
        document.getElementById('user-avatar').textContent =
            user.username[0].toUpperCase();
        document.getElementById('user-name').textContent = user.username;
    }

    // Load initial membership function plot
    loadVizPlot('fever');
});

// ─── Slider Updates ────────────────────────────────────────────
const sliderUnits = {
    fever: '°F',
    cough: '/10',
    headache: '/10',
    fatigue: '/10',
    age: ' yrs',
    oxygen: '%',
    heart_rate: ' bpm',
};

function updateSlider(name, value) {
    const display = document.getElementById(`${name}-value`);
    if (display) {
        display.textContent = `${value}${sliderUnits[name] || ''}`;
    }

    // Update slider track fill color based on value
    const slider = document.getElementById(`${name}-slider`);
    if (slider) {
        const min = parseFloat(slider.min);
        const max = parseFloat(slider.max);
        const pct = ((value - min) / (max - min)) * 100;
        // Visual feedback — the CSS gradient handles the color
    }
}

// ─── Optional Symptoms Toggle ──────────────────────────────────
let optionalOpen = false;

function toggleOptional() {
    optionalOpen = !optionalOpen;
    const toggle = document.getElementById('optional-toggle');
    const content = document.getElementById('optional-symptoms');

    toggle.classList.toggle('open', optionalOpen);
    content.classList.toggle('open', optionalOpen);
}

// ─── Prediction ────────────────────────────────────────────────
async function runPrediction() {
    const btn = document.getElementById('predict-btn');
    const btnText = btn.querySelector('.btn-text');
    const overlay = document.getElementById('loading-overlay');

    // Gather symptom values
    const symptoms = {
        fever: parseFloat(document.getElementById('fever-slider').value),
        cough: parseFloat(document.getElementById('cough-slider').value),
        headache: parseFloat(document.getElementById('headache-slider').value),
        fatigue: parseFloat(document.getElementById('fatigue-slider').value),
    };

    // Include optional params if section is open
    if (optionalOpen) {
        symptoms.age = parseFloat(document.getElementById('age-slider').value);
        symptoms.oxygen = parseFloat(document.getElementById('oxygen-slider').value);
        symptoms.heart_rate = parseFloat(document.getElementById('heart_rate-slider').value);
    }

    // Loading state
    btnText.textContent = 'Analyzing...';
    const spinner = document.createElement('span');
    spinner.className = 'spinner';
    btn.prepend(spinner);
    btn.disabled = true;
    overlay.classList.add('visible');

    try {
        const result = await apiRequest('/api/predict/', {
            method: 'POST',
            body: JSON.stringify(symptoms),
        });

        displayResult(result);
        showToast(`Risk assessed: ${result.risk_level}`, 
            result.risk_level === 'High' ? 'error' : 
            result.risk_level === 'Medium' ? 'info' : 'success');

        // Show high-risk alert banner
        if (result.risk_level === 'High') {
            showAlertBanner(
                '⚠️ HIGH RISK DETECTED — Immediate medical attention is recommended. ' +
                'Please consult a healthcare professional as soon as possible.',
                'alert-danger'
            );
        }

    } catch (err) {
        showToast(err.message || 'Prediction failed', 'error');
    } finally {
        spinner.remove();
        btnText.textContent = '🧠 Analyze Symptoms';
        btn.disabled = false;
        overlay.classList.remove('visible');
    }
}

// ─── Display Result ────────────────────────────────────────────
function displayResult(result) {
    // Hide empty state, show result
    document.getElementById('empty-result').style.display = 'none';
    const container = document.getElementById('result-container');
    container.classList.add('visible');

    // Risk score animation
    animateScore(result.risk_score);

    // Risk badge
    const badge = document.getElementById('risk-badge');
    badge.textContent = result.severity_label;
    badge.className = `risk-badge ${result.risk_level.toLowerCase()}`;

    // Result icon
    const iconContainer = document.getElementById('result-icon-container');
    iconContainer.className = `card-icon ${result.risk_level === 'High' ? 'danger' : result.risk_level === 'Medium' ? 'warning' : 'success'}`;

    // Timestamp
    document.getElementById('result-timestamp').textContent = `Prediction #${result.prediction_id}`;

    // Risk gauge chart
    createRiskGauge(result.risk_score, result.risk_level);

    // Disease list
    const diseaseList = document.getElementById('disease-list');
    diseaseList.innerHTML = result.diseases.map((d, i) => `
        <div class="disease-card stagger-item">
            <div class="disease-name">${d.name}</div>
            <div class="disease-probability" style="color: ${result.color};">${d.probability}</div>
            <div class="disease-description">${d.description}</div>
        </div>
    `).join('');

    // Advice box
    const adviceBox = document.getElementById('advice-box');
    adviceBox.className = `advice-box ${result.risk_level.toLowerCase()}`;
    adviceBox.textContent = result.advice;

    // Contributing factors
    const factorsList = document.getElementById('factors-list');
    factorsList.innerHTML = result.contributing_factors
        .filter(f => f.contribution > 0)
        .map(f => {
            const pct = (f.contribution * 100);
            const color = pct > 60 ? '#ef4444' : pct > 30 ? '#f59e0b' : '#10b981';
            return `
                <div class="factor-item stagger-item">
                    <div class="factor-name">${f.symptom}</div>
                    <div class="factor-bar-container">
                        <div class="factor-bar" style="width: ${pct}%; background: ${color};"></div>
                    </div>
                    <div class="factor-value">${pct.toFixed(0)}%</div>
                </div>
            `;
        }).join('') || '<p style="color: var(--text-muted);">No significant contributing factors detected.</p>';

    // Rules fired
    const rulesList = document.getElementById('rules-list');
    rulesList.innerHTML = result.rules_fired.slice(0, 10).map(r => {
        const pct = (r.strength * 100);
        const color = pct > 60 ? '#ef4444' : pct > 30 ? '#f59e0b' : '#10b981';
        return `
            <div class="rule-item stagger-item">
                <span class="rule-id">${r.rule_id}</span>
                <div class="rule-strength-bar">
                    <div class="rule-strength-fill" style="width: ${pct}%; background: ${color};"></div>
                </div>
                <span class="rule-description">${r.description}</span>
                <span class="rule-strength-value">${r.strength.toFixed(3)}</span>
            </div>
        `;
    }).join('') || '<p style="color: var(--text-muted);">No rules activated with this input combination.</p>';

    // Explanation
    document.getElementById('explanation-text').textContent = result.explanation;

    // Smooth scroll to results
    container.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ─── Animate Score ─────────────────────────────────────────────
function animateScore(targetScore) {
    const el = document.getElementById('risk-score-number');
    let current = 0;
    const duration = 1000;
    const step = targetScore / (duration / 16);

    function tick() {
        current += step;
        if (current >= targetScore) {
            el.textContent = targetScore.toFixed(1);
            return;
        }
        el.textContent = current.toFixed(1);
        requestAnimationFrame(tick);
    }

    requestAnimationFrame(tick);
}

// ─── Alert Banner ──────────────────────────────────────────────
function showAlertBanner(text, className) {
    const banner = document.getElementById('alert-banner');
    banner.className = `alert-banner visible ${className}`;
    document.getElementById('alert-text').textContent = text;
}

function closeAlert() {
    document.getElementById('alert-banner').classList.remove('visible');
}

// ─── Visualization ─────────────────────────────────────────────
async function loadVizPlot(variableName) {
    // Update active tab
    document.querySelectorAll('.viz-tab').forEach(tab => {
        tab.classList.remove('active');
    });
    event.target.classList.add('active');

    const content = document.getElementById('viz-content');
    content.innerHTML = '<div class="skeleton" style="width: 100%; height: 300px;"></div>';

    try {
        const data = await apiRequest(`/api/visualize/membership/${variableName}`);
        content.innerHTML = `
            <img src="data:image/png;base64,${data.image}"
                 alt="${variableName} membership functions"
                 style="max-height: 400px;">
        `;
    } catch (err) {
        content.innerHTML = `
            <div class="empty-state" style="padding: 2rem;">
                <p>Failed to load visualization: ${err.message}</p>
            </div>
        `;
    }
}
