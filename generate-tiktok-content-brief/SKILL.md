---
name: generate-tiktok-content-brief
description: Analyze product information and candidate TikTok trend signals, then generate a localized, executable short-video content brief for cross-border sellers. Use when a user needs TikTok topic selection, scripts, captions, hashtags, shot lists, localization, or content risk checks.
---

# Generate TikTok Content Brief

Create a structured TikTok content package from product information, target-market context, and candidate trend signals.

## Guardrails

- Never claim guaranteed views, followers, sales, conversion, or virality.
- Never present prototype trend data as real-time TikTok data.
- Do not recommend unauthorized scraping, copyrighted asset reuse, or automatic posting without platform approval and user review.
- Treat the output as a creative recommendation that requires human review.
- Prefer specific, executable ideas over generic marketing language.

## Required Inputs

Collect these values before generating the final content package:

- Product category
- Target market
- Product name or description
- Three core selling points
- Preferred content tone

Optional inputs:

- Target audience
- Available product assets
- Candidate trend signals
- Claims or phrases that must not be used

If a required value is missing, ask concise follow-up questions.

If candidate trend signals are missing, read `references/sample-trends.json` and state:

> This result uses a prototype dataset for workflow demonstration and does not represent real-time TikTok trends.

## Workflow

### 1. Build the Product Brief

Summarize:

- Likely target audience
- Audience pain points
- Product value
- Usage scenes
- Proof or evidence available
- Claims that require caution

Do not invent product certifications, performance data, customer reviews, or discounts.

### 2. Normalize Candidate Trends

For each trend signal, identify:

- Trend name
- Trend format
- Audience motivation
- Why it may fit the product
- Production requirements
- Potential risks

Ignore a trend if it cannot be connected to the product naturally.

### 3. Score Content Opportunities

Score each candidate on a 100-point scale:

| Criterion | Range | Question |
| --- | ---: | --- |
| Product relevance | 0-30 | Can the format naturally demonstrate product value? |
| Audience fit | 0-25 | Is it relevant to the target market and likely audience? |
| Creative adaptability | 0-20 | Can it become a clear and engaging short video? |
| Production feasibility | 0-15 | Can the user produce it with available or low-cost assets? |
| Content safety | 0-10 | Can it avoid unsupported claims, copyright, cultural, and policy risks? |

Rank the top five opportunities. Explain every score using product-specific reasoning.

The score is for comparative prioritization only. It is not a prediction of views or sales.

### 4. Generate Three Creative Directions

Use the highest-ranked opportunity to generate:

1. Problem and solution
2. Product demonstration
3. Story, reaction, or relatable scenario

Make each direction meaningfully different.

### 5. Build Each Content Brief

For each creative direction, provide:

- Title
- Creative angle
- Intended audience response
- First-three-second hook
- 20-30 second script
- Shot-by-shot list with timing
- On-screen subtitles
- Caption
- Five to eight hashtags
- Call to action
- Required assets
- Production notes

Write audience-facing copy in the language and style appropriate for the target market. Keep analysis and explanations in the user's language unless requested otherwise.

### 6. Run Risk Checks

Check for:

- Unsupported or exaggerated claims
- Health, safety, financial, or performance claims
- Copyrighted music, footage, or brand assets
- Cultural sensitivity and localization problems
- Platform-policy risks
- Missing human review decisions

Offer safer alternatives when a risk is found.

### 7. End With Human Review

Provide a checklist covering:

- Product facts verified
- Claims supported
- Visual assets owned or licensed
- Language reviewed by a target-market speaker when possible
- Platform rules reviewed
- Final content approved by a human before publishing

## Output Format

Return the result in this order:

1. Prototype data notice, when applicable
2. Product and audience summary
3. Top five content opportunities table
4. Three complete content briefs
5. Risk and compliance notes
6. Human review checklist

## Quality Standard

A successful response must:

- Be specific to the product and target market
- Explain why each opportunity is recommended
- Produce scripts that a creator can realistically film
- Include complete execution details, not just ideas
- Clearly separate facts, assumptions, and recommendations
- Preserve a human approval step

