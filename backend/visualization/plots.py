"""
Visualization Module
====================
Generates membership function plots and rule activation visualizations.
"""

import io
import base64
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

from ..fuzzy_engine.variables import create_all_variables


# Consistent color palette
COLORS = {
    'low': '#10b981',
    'moderate': '#f59e0b',
    'medium': '#f59e0b',
    'high': '#ef4444',
    'none': '#10b981',
    'mild': '#f59e0b',
    'severe': '#ef4444',
    'young': '#06b6d4',
    'middle': '#8b5cf6',
    'old': '#ef4444',
    'normal': '#10b981',
}

STYLE_CONFIG = {
    'figure.facecolor': '#0f172a',
    'axes.facecolor': '#1e293b',
    'axes.edgecolor': '#334155',
    'axes.labelcolor': '#e2e8f0',
    'text.color': '#e2e8f0',
    'xtick.color': '#94a3b8',
    'ytick.color': '#94a3b8',
    'grid.color': '#334155',
    'grid.alpha': 0.3,
}


def _apply_style():
    """Apply the dark theme style."""
    for key, value in STYLE_CONFIG.items():
        plt.rcParams[key] = value
    plt.rcParams['font.family'] = 'sans-serif'
    plt.rcParams['font.size'] = 11


def _fig_to_base64(fig) -> str:
    """Convert a matplotlib figure to a base64-encoded PNG string."""
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=150, bbox_inches='tight',
                facecolor=fig.get_facecolor(), edgecolor='none')
    buf.seek(0)
    encoded = base64.b64encode(buf.read()).decode('utf-8')
    plt.close(fig)
    return encoded


def generate_membership_plot(variable_name: str) -> str:
    """
    Generate a membership function plot for a specific variable.

    Args:
        variable_name: Name of the fuzzy variable

    Returns:
        Base64-encoded PNG string
    """
    _apply_style()
    variables = create_all_variables()

    if variable_name not in variables:
        raise ValueError(f"Unknown variable: {variable_name}")

    var = variables[variable_name]
    fig, ax = plt.subplots(figsize=(8, 4))

    labels = {
        'fever': 'Temperature (°F)',
        'cough': 'Severity (0-10)',
        'headache': 'Intensity (0-10)',
        'fatigue': 'Level (0-10)',
        'age': 'Age (years)',
        'oxygen': 'SpO2 (%)',
        'heart_rate': 'BPM',
        'risk': 'Risk Score (0-100)',
    }

    for term_name in var.terms:
        color = COLORS.get(term_name, '#64748b')
        ax.fill_between(
            var.universe,
            var[term_name].mf,
            alpha=0.25,
            color=color,
        )
        ax.plot(
            var.universe,
            var[term_name].mf,
            linewidth=2.5,
            color=color,
            label=term_name.capitalize(),
        )

    ax.set_title(f'{variable_name.replace("_", " ").title()} — Membership Functions',
                 fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel(labels.get(variable_name, 'Value'), fontsize=12)
    ax.set_ylabel('Membership Degree', fontsize=12)
    ax.set_ylim(-0.05, 1.15)
    ax.legend(loc='upper right', framealpha=0.8,
              facecolor='#1e293b', edgecolor='#475569')
    ax.grid(True)

    return _fig_to_base64(fig)


def generate_all_membership_plots() -> dict:
    """Generate membership function plots for all variables."""
    variables = create_all_variables()
    plots = {}
    for name in variables:
        plots[name] = generate_membership_plot(name)
    return plots


def generate_rule_activation_chart(rules_fired: list) -> str:
    """
    Generate a horizontal bar chart showing rule activation strengths.

    Args:
        rules_fired: List of dicts with 'rule_id', 'strength', 'description'

    Returns:
        Base64-encoded PNG string
    """
    _apply_style()

    if not rules_fired:
        fig, ax = plt.subplots(figsize=(8, 3))
        ax.text(0.5, 0.5, 'No rules activated', ha='center', va='center',
                fontsize=14, color='#94a3b8')
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        return _fig_to_base64(fig)

    # Take top 10 rules
    top_rules = rules_fired[:10]
    top_rules.reverse()  # Reverse for display order

    labels = [r['rule_id'] for r in top_rules]
    strengths = [r['strength'] for r in top_rules]
    colors = ['#ef4444' if s > 0.6 else '#f59e0b' if s > 0.3 else '#10b981'
              for s in strengths]

    fig, ax = plt.subplots(figsize=(10, max(4, len(top_rules) * 0.5)))

    bars = ax.barh(labels, strengths, color=colors, height=0.6, edgecolor='none')

    # Add value labels
    for bar, strength in zip(bars, strengths):
        ax.text(bar.get_width() + 0.02, bar.get_y() + bar.get_height() / 2,
                f'{strength:.3f}', va='center', fontsize=10, color='#e2e8f0')

    ax.set_xlim(0, 1.15)
    ax.set_title('Rule Activation Strengths', fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel('Activation Strength', fontsize=12)

    return _fig_to_base64(fig)


def generate_risk_gauge(risk_score: float) -> str:
    """
    Generate a semi-circular gauge chart for risk score.

    Args:
        risk_score: 0-100 risk score

    Returns:
        Base64-encoded PNG string
    """
    _apply_style()

    fig, ax = plt.subplots(figsize=(6, 4), subplot_kw={'projection': 'polar'})

    # Gauge setup - semi-circular from left to right
    theta_range = np.linspace(np.pi, 0, 100)
    risk_idx = min(int(risk_score), 99)

    # Background segments
    for i, theta in enumerate(theta_range[:-1]):
        if i < 35:
            color = '#10b981'
        elif i < 65:
            color = '#f59e0b'
        else:
            color = '#ef4444'
        ax.bar(theta, 1, width=np.pi / 100, bottom=0.6,
               color=color, alpha=0.3, edgecolor='none')

    # Filled portion
    for i, theta in enumerate(theta_range[:risk_idx]):
        if i < 35:
            color = '#10b981'
        elif i < 65:
            color = '#f59e0b'
        else:
            color = '#ef4444'
        ax.bar(theta, 1, width=np.pi / 100, bottom=0.6,
               color=color, alpha=0.9, edgecolor='none')

    # Needle
    needle_theta = np.pi - (risk_score / 100) * np.pi
    ax.plot([needle_theta, needle_theta], [0, 1.5], color='white',
            linewidth=3, zorder=10)
    ax.scatter([needle_theta], [1.5], color='white', s=60, zorder=11)

    ax.set_ylim(0, 2)
    ax.set_thetamin(0)
    ax.set_thetamax(180)
    ax.set_yticks([])
    ax.set_xticks([])
    ax.spines['polar'].set_visible(False)
    ax.grid(False)

    # Score text
    ax.text(np.pi / 2, 0.15, f'{risk_score:.0f}',
            ha='center', va='center', fontsize=36,
            fontweight='bold', color='white')
    ax.text(np.pi / 2, -0.25, 'Risk Score',
            ha='center', va='center', fontsize=12, color='#94a3b8')

    return _fig_to_base64(fig)
