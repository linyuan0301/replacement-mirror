# 🪞 Replacement Mirror

A CLI tool that analyzes a description of your work and tells you how replaceable it is by AI — and how much of a "human multiplier" edge you still hold.

## Install

```bash
pip install rich
```

Python 3.8+ required. No other dependencies.

## Usage

### Interactive mode

```bash
python mirror.py
```

Paste or type your work description, then type `END` on a new line.

### Argument mode

```bash
python mirror.py '最近在做一个 agent 项目，主要工作是写测试用例、调各种 API、做一些数据清洗，同时负责和客户沟通需求、做产品方向判断'
```

### File mode

```bash
python mirror.py --file input.txt
```

## What it shows

| Section | Description |
|---|---|
| Segment table | Each sentence/clause scored for replacement risk (red █) and multiplier value (green ▓) |
| Summary panel | Overall scores + `multiplier_edge` with risk level |
| Risk interpretation | Plain-language takeaway (HIGH / MEDIUM / LOW) |
| Hit words | Which specific words triggered replaceable vs. multiplier signals |

## multiplier_edge formula

```
multiplier_edge = clamp(
    (multiplier_score - replacement_score × 0.5) × (1 + len(multiplier_hits) × 0.05),
    0.0, 1.0
)
```

- `multiplier_score`: average weight of all multiplier-signal words found
- `replacement_score`: average weight of all replaceable-signal words found
- Each additional multiplier hit adds a small bonus (+5%)

**Risk thresholds:**

| multiplier_edge | Risk |
|---|---|
| < 0.30 | HIGH — most work is AI-coverable |
| 0.30 – 0.60 | MEDIUM — some human edge, stay alert |
| > 0.60 | LOW — strong human multiplier advantage |

## Example

Input:
```
最近在做一个 agent 项目，主要工作是写测试用例、调各种 API、做一些数据清洗，同时负责和客户沟通需求、做产品方向判断
```

Expected output (approximate):
- `replaceable_hits`: 写测试用例, 调 api, 数据清洗
- `multiplier_hits`: 客户, 判断
- `multiplier_edge`: ~0.40–0.55
- Risk level: **MEDIUM**

## Future extensions

- **LLM-powered analysis**: pass segments to Claude/GPT for nuanced, context-aware scoring instead of keyword matching
- **Career trajectory view**: track how your edge score changes over time
- **Job description mode**: analyze a JD to assess how replaceable the role is before applying
- **Team audit**: batch analyze multiple people's role descriptions
- **Skill gap suggestions**: recommend multiplier skills to develop based on your current profile
