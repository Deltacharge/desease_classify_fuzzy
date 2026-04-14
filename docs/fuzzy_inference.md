# Fuzzy Inference System — Detailed Explanation

## What is Fuzzy Logic?

Unlike traditional binary logic (true/false, 0/1), **fuzzy logic** allows values to be partially true — represented as a degree of membership between 0 and 1. This makes it ideal for medical diagnosis where symptoms exist on a spectrum.

For example:
- A fever of 99.5°F is **partially** "Low" (0.3) and **partially** "Moderate" (0.7)
- A binary system would force it into one category

---

## Fuzzy Inference Process

```mermaid
graph LR
    A["Crisp Inputs<br>(e.g., fever=101°F)"] --> B["Fuzzification<br>(compute memberships)"]
    B --> C["Rule Evaluation<br>(apply 25 rules)"]
    C --> D["Aggregation<br>(combine rule outputs)"]
    D --> E["Defuzzification<br>(centroid method)"]
    E --> F["Crisp Output<br>(risk score: 62.5)"]
```

### Step 1: Fuzzification

Convert crisp input values to fuzzy membership values:

**Example: Fever = 101°F**
- μ_Low(101) = 0.0 (not low at all)
- μ_Moderate(101) = 0.4 (somewhat moderate)
- μ_High(101) = 0.5 (somewhat high)

### Step 2: Rule Evaluation (Mamdani)

Each rule uses AND/OR operators:
- **AND** = minimum of membership values
- **OR** = maximum of membership values

**Example Rule:** IF Fever=High AND Cough=Severe → Risk=High

If μ_FeverHigh = 0.5 and μ_CoughSevere = 0.7:
- Rule strength = min(0.5, 0.7) = **0.5**
- This clips the "High Risk" membership function at 0.5

### Step 3: Aggregation

All rule outputs are combined using the maximum operation.

### Step 4: Defuzzification (Centroid)

The aggregated fuzzy output is converted to a crisp number using the centroid method:

```
risk_score = ∫(x · μ(x) dx) / ∫(μ(x) dx)
```

This gives us a single number between 0 and 100.

---

## Membership Functions

### Fever (°F)

| Fuzzy Set | Type | Parameters | Interpretation |
|---|---|---|---|
| Low | Trapezoidal | [95, 95, 97, 99] | Normal body temperature |
| Moderate | Triangular | [97, 99.5, 102] | Mild to moderate fever |
| High | Trapezoidal | [100, 102, 104, 104] | High fever |

### Cough (0–10)

| Fuzzy Set | Type | Parameters | Interpretation |
|---|---|---|---|
| None | Trapezoidal | [0, 0, 1, 3] | No significant cough |
| Mild | Triangular | [1, 4, 7] | Occasional or mild cough |
| Severe | Trapezoidal | [5, 7, 10, 10] | Persistent severe cough |

### Headache / Fatigue (0–10)

| Fuzzy Set | Type | Parameters |
|---|---|---|
| Low | Trapezoidal | [0, 0, 1, 4] |
| Medium | Triangular | [2, 5, 8] |
| High | Trapezoidal | [6, 8, 10, 10] |

### Risk Output (0–100)

| Fuzzy Set | Type | Parameters | Disease Mapping |
|---|---|---|---|
| Low | Trapezoidal | [0, 0, 20, 40] | Common Cold |
| Medium | Triangular | [25, 50, 75] | Flu / Viral Infection |
| High | Trapezoidal | [60, 80, 100, 100] | COVID-like / Severe Infection |

---

## Complete Rule Base (25 Rules)

### Low Risk Rules (R1–R7)

| # | Antecedents | Consequent |
|---|---|---|
| R1 | Fever=Low ∧ Cough=None ∧ Headache=Low ∧ Fatigue=Low | Risk=Low |
| R2 | Fever=Low ∧ Cough=None | Risk=Low |
| R3 | Fever=Low ∧ Headache=Low | Risk=Low |
| R4 | Age=Young ∧ Fatigue=Low ∧ Fever=Low | Risk=Low |
| R5 | Oxygen=High ∧ Fever=Low ∧ Cough=None | Risk=Low |
| R6 | HeartRate=Normal ∧ Fever=Low ∧ Fatigue=Low | Risk=Low |
| R7 | Cough=Mild ∧ Fever=Low ∧ Headache=Low ∧ Fatigue=Low | Risk=Low |

### Medium Risk Rules (R8–R16)

| # | Antecedents | Consequent |
|---|---|---|
| R8 | Fever=Moderate ∧ Cough=Mild | Risk=Medium |
| R9 | Fatigue=High ∧ Headache=Medium | Risk=Medium |
| R10 | Fever=Moderate ∧ Headache=Medium | Risk=Medium |
| R11 | Fatigue=Medium ∧ Cough=Mild | Risk=Medium |
| R12 | Age=Middle ∧ Fever=Moderate ∧ Fatigue=Medium | Risk=Medium |
| R13 | Oxygen=Normal ∧ Fever=Moderate ∧ Cough=Mild | Risk=Medium |
| R14 | Headache=Medium ∧ Fatigue=Medium | Risk=Medium |
| R15 | Cough=Mild ∧ Fever=Moderate ∧ Fatigue=Low | Risk=Medium |
| R16 | Fever=Low ∧ Headache=High | Risk=Medium |

### High Risk Rules (R17–R25)

| # | Antecedents | Consequent |
|---|---|---|
| R17 | Fever=High ∧ Cough=Severe | Risk=High |
| R18 | Fever=High ∧ Fatigue=High | Risk=High |
| R19 | Fever=High ∧ Headache=High | Risk=High |
| R20 | Oxygen=Low ∧ Fever=High | Risk=High |
| R21 | Age=Old ∧ Fatigue=High ∧ Fever=High | Risk=High |
| R22 | HeartRate=High ∧ Fever=High | Risk=High |
| R23 | Cough=Severe ∧ Fatigue=High ∧ Headache=High | Risk=High |
| R24 | Oxygen=Low ∧ Cough=Severe | Risk=High |
| R25 | Fever=High ∧ Cough=Severe ∧ Headache=High ∧ Fatigue=High | Risk=High |

---

## Disease Mapping

| Risk Score | Risk Level | Primary Disease | Urgency |
|---|---|---|---|
| 0–35 | Low | Common Cold / Allergies | Routine |
| 35–65 | Medium | Flu / Viral Infection | Soon (24-48h) |
| 65–100 | High | COVID-like / Pneumonia | Immediate |

---

## Explainability

The system provides three levels of explanation:

1. **Contributing Factors** — Ranks each symptom by how much it contributed to the risk (based on membership in "high/severe" fuzzy sets)

2. **Activated Rules** — Lists which of the 25 rules fired and their activation strength (0–1)

3. **Natural Language Explanation** — Human-readable text explaining the prediction, including which symptoms drove the result and what the risk level means clinically
