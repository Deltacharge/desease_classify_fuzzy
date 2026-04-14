#!/usr/bin/env python3
"""
Fuzzy Logic Disease Diagnosis — CLI Interface
===============================================
Interactive command-line interface for testing the fuzzy logic engine.

Usage:
    python cli.py                          # Interactive mode
    python cli.py --fever 102 --cough 7    # Direct input mode
"""

import argparse
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich import box

from backend.fuzzy_engine.engine import FuzzyDiagnosisEngine
from backend.fuzzy_engine.disease_mapper import map_risk_to_disease


console = Console()


def get_risk_color(level: str) -> str:
    """Get rich color string for risk level."""
    return {
        'Low': 'green',
        'Medium': 'yellow',
        'High': 'red',
    }.get(level, 'white')


def display_result(result: dict, disease_info: dict):
    """Display prediction result in a formatted way."""
    risk_color = get_risk_color(result['risk_level'])

    # Risk Score Panel
    console.print()
    score_text = Text()
    score_text.append(f" {result['risk_score']:.1f}", style=f"bold {risk_color}")
    score_text.append(" / 100", style="dim")

    console.print(Panel(
        score_text,
        title="[bold]Risk Score[/bold]",
        title_align="left",
        border_style=risk_color,
        padding=(1, 4),
    ))

    # Risk Level
    console.print(f"  Risk Level: [{risk_color} bold]{result['risk_level']} Risk[/{risk_color} bold]")
    console.print(f"  Urgency: [bold]{disease_info['urgency']}[/bold]")
    console.print()

    # Diseases Table
    disease_table = Table(
        title="🦠 Possible Conditions",
        box=box.ROUNDED,
        border_style="dim",
        title_style="bold",
    )
    disease_table.add_column("Disease", style="bold")
    disease_table.add_column("Probability", style=risk_color)
    disease_table.add_column("Description")

    for d in disease_info['diseases']:
        disease_table.add_row(d['name'], d['probability'], d['description'])

    console.print(disease_table)
    console.print()

    # Contributing Factors
    factor_table = Table(
        title="📈 Contributing Factors",
        box=box.ROUNDED,
        border_style="dim",
        title_style="bold",
    )
    factor_table.add_column("Symptom", style="bold")
    factor_table.add_column("Contribution")
    factor_table.add_column("Bar", min_width=20)

    for f in result['contributing_factors']:
        if f['contribution'] > 0.01:
            pct = f['contribution'] * 100
            bar_len = int(pct / 5)
            bar = '█' * bar_len + '░' * (20 - bar_len)

            if pct > 60:
                color = 'red'
            elif pct > 30:
                color = 'yellow'
            else:
                color = 'green'

            factor_table.add_row(
                f['symptom'],
                f"[{color}]{pct:.0f}%[/{color}]",
                f"[{color}]{bar}[/{color}]",
            )

    console.print(factor_table)
    console.print()

    # Rules Fired
    if result['rules_fired']:
        rules_table = Table(
            title="⚡ Activated Rules",
            box=box.ROUNDED,
            border_style="dim",
            title_style="bold",
        )
        rules_table.add_column("Rule", style="bold cyan", min_width=5)
        rules_table.add_column("Strength")
        rules_table.add_column("Description")

        for r in result['rules_fired'][:10]:
            strength = f"{r['strength']:.3f}"
            rules_table.add_row(r['rule_id'], strength, r['description'])

        console.print(rules_table)
        console.print()

    # Advice
    console.print(Panel(
        disease_info['advice'],
        title="[bold]💡 Medical Advice[/bold]",
        border_style=risk_color,
        padding=(1, 2),
    ))

    # Explanation
    console.print()
    console.print(Panel(
        disease_info['explanation'],
        title="[bold]📝 Detailed Explanation[/bold]",
        border_style="dim",
        padding=(1, 2),
    ))


def interactive_mode():
    """Run in interactive mode, prompting for each symptom."""
    console.print(Panel(
        "[bold]🧬 Fuzzy Logic Disease Diagnosis System[/bold]\n"
        "[dim]Interactive CLI Mode — Enter patient symptoms[/dim]",
        border_style="blue",
        padding=(1, 2),
    ))

    symptoms = {}

    # Required symptoms
    console.print("\n[bold cyan]Required Symptoms:[/bold cyan]")

    fever = console.input("  🌡️  Fever (°F) [95-104, default 98.6]: ").strip()
    symptoms['fever'] = float(fever) if fever else 98.6

    cough = console.input("  😷  Cough severity [0-10, default 0]: ").strip()
    symptoms['cough'] = float(cough) if cough else 0

    headache = console.input("  🤕  Headache intensity [0-10, default 0]: ").strip()
    symptoms['headache'] = float(headache) if headache else 0

    fatigue = console.input("  😴  Fatigue level [0-10, default 0]: ").strip()
    symptoms['fatigue'] = float(fatigue) if fatigue else 0

    # Optional symptoms
    console.print("\n[bold cyan]Optional Parameters (press Enter to skip):[/bold cyan]")

    age = console.input("  👤  Age [0-100]: ").strip()
    if age:
        symptoms['age'] = float(age)

    oxygen = console.input("  💨  Oxygen saturation [80-100%]: ").strip()
    if oxygen:
        symptoms['oxygen'] = float(oxygen)

    heart_rate = console.input("  ❤️  Heart rate [40-200 bpm]: ").strip()
    if heart_rate:
        symptoms['heart_rate'] = float(heart_rate)

    return symptoms


def parse_args():
    """Parse command-line arguments for direct input mode."""
    parser = argparse.ArgumentParser(
        description='Fuzzy Logic Disease Diagnosis System — CLI',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument('--fever', type=float, help='Body temperature in °F (95-104)')
    parser.add_argument('--cough', type=float, help='Cough severity (0-10)')
    parser.add_argument('--headache', type=float, help='Headache intensity (0-10)')
    parser.add_argument('--fatigue', type=float, help='Fatigue level (0-10)')
    parser.add_argument('--age', type=float, help='Patient age (0-100)')
    parser.add_argument('--oxygen', type=float, help='Oxygen saturation (80-100%)')
    parser.add_argument('--heart-rate', type=float, dest='heart_rate', help='Heart rate (40-200 bpm)')
    parser.add_argument('--interactive', '-i', action='store_true', help='Run in interactive mode')

    return parser.parse_args()


def main():
    args = parse_args()

    # Determine mode
    if args.interactive or args.fever is None:
        symptoms = interactive_mode()
    else:
        symptoms = {
            'fever': args.fever,
            'cough': args.cough or 0,
            'headache': args.headache or 0,
            'fatigue': args.fatigue or 0,
        }
        if args.age is not None:
            symptoms['age'] = args.age
        if args.oxygen is not None:
            symptoms['oxygen'] = args.oxygen
        if args.heart_rate is not None:
            symptoms['heart_rate'] = args.heart_rate

    # Display input summary
    console.print()
    input_table = Table(title="📋 Input Summary", box=box.ROUNDED, border_style="dim")
    input_table.add_column("Symptom", style="bold")
    input_table.add_column("Value", justify="right")

    for key, val in symptoms.items():
        input_table.add_row(key.replace('_', ' ').title(), str(val))

    console.print(input_table)

    # Run prediction
    console.print("\n[dim]Running fuzzy inference...[/dim]\n")

    engine = FuzzyDiagnosisEngine()
    result = engine.predict(symptoms)

    disease_info = map_risk_to_disease(
        result['risk_score'],
        result['risk_level'],
        result['contributing_factors'],
    )

    display_result(result, disease_info)


if __name__ == '__main__':
    main()
