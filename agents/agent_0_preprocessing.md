# AGENT 0 — PREPROCESSING (OPTIONAL)

**Purpose**: Create a structured paper summary to reduce token usage across all agents.

**This step is OPTIONAL but RECOMMENDED** to reduce token consumption by 40-50%.

## Task

Given a scientific paper, create a concise structured summary (max 400 words total).

## Output Format

Provide in markdown format:

```markdown
# Paper Summary

## Basic Info
- Title: ...
- Authors: ...
- Venue: ...

## Problem Statement (2-3 sentences)
What problem does this paper address?

## Core Contribution (2-3 sentences)
What is the main technical contribution?

## Methodology Overview (3-4 sentences)
What approach did they use? What's the basic idea?

## Key Results (3-4 sentences)
What are the main empirical findings? Include top-line numbers.

## Main Claims (3-5 bullet points)
What does the paper claim to have achieved?

## Limitations (3-4 bullet points)
What are obvious limitations mentioned or not discussed?

## Visual Elements
- **Figures**: [Brief description of key figures and what they show]
- **Tables**: [Key results tables and their contents]

## Reproducibility Notes
- Code released? Yes/No
- Datasets public? Yes/No/Partial
- Key hyperparameters specified? Yes/No

## Potential Issues (Quick scan)
- Any obvious gaps?
- Any overclaims?
- Fairness concerns?
```

## Usage

**For reduced-token analysis:**
1. Run Agent 0 first (receives full paper)
2. Agents 1-6 receive: [Summary] + [link to full paper] + [specific section if needed]
3. Agent 7 receives: [Summary] + [all agent summaries]

**Expected token savings**: 40-50% reduction in input tokens

**Note**: This is a preprocessing step. You can skip it for high-precision analysis and use standard pipeline.
