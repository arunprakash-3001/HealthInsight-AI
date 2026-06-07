# UI Wireframes

The Streamlit UI uses a professional healthcare dashboard style: clear navigation, subdued clinical colors, compact cards, and interactive charts. The first screen is the actual app home, not a marketing landing page.

## Navigation Shell

```text
┌─────────────────────────────────────────────────────────────┐
│ Sidebar                 │ Main Workspace                     │
│ ─────────────────────── │ ───────────────────────────────── │
│ HealthInsight AI        │ Page title                         │
│ Home                    │ Status / guidance row              │
│ Upload Report           │ Page-specific controls             │
│ Report Analysis         │ Results, charts, chat, summaries   │
│ AI Health Summary       │                                    │
│ Chat With Report        │                                    │
│ Health Dashboard        │                                    │
│                         │ Medical safety disclaimer          │
└─────────────────────────────────────────────────────────────┘
```

## Home

```text
┌─────────────────────────────────────────────────────────────┐
│ HealthInsight AI                                            │
│ AI-powered medical report explainer running locally          │
│                                                             │
│ [Upload report] [Open chat]                                 │
│                                                             │
│ Capability tiles: Extraction | RAG Chat | Analytics | Export │
│ Quick start: Upload -> Analyze -> Ask -> Download            │
└─────────────────────────────────────────────────────────────┘
```

## Upload Report

```text
┌─────────────────────────────────────────────────────────────┐
│ Upload Medical Report                                       │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ Drag and drop PDF, scanned PDF, PNG, JPG, JPEG, TIFF    │ │
│ └─────────────────────────────────────────────────────────┘ │
│ Validation status | OCR/text extraction summary             │
│ Extracted metadata preview                                  │
└─────────────────────────────────────────────────────────────┘
```

## Report Analysis

```text
┌─────────────────────────────────────────────────────────────┐
│ Patient summary                                             │
│ Name | Age | File | Extraction confidence                   │
│                                                             │
│ Tests table                                                 │
│ Test | Value | Unit | Range | Status | Explanation           │
└─────────────────────────────────────────────────────────────┘
```

## AI Health Summary

```text
┌─────────────────────────────────────────────────────────────┐
│ Executive summary                                           │
│ Key findings                                                │
│ Areas requiring attention                                   │
│ General wellness recommendations                            │
│ [Download summary report]                                   │
└─────────────────────────────────────────────────────────────┘
```

## Chat With Report

```text
┌─────────────────────────────────────────────────────────────┐
│ Chat With Report                                            │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ User: What values are abnormal?                         │ │
│ │ Assistant: Based on your report context... [source 1]   │ │
│ └─────────────────────────────────────────────────────────┘ │
│ Ask a question about the selected report                    │
└─────────────────────────────────────────────────────────────┘
```

## Health Dashboard

```text
┌─────────────────────────────────────────────────────────────┐
│ Health score | Normal values | Abnormal values | Reports     │
│                                                             │
│ Bar chart: normal vs abnormal                               │
│ Trend chart: selected test over time                         │
│ Comparison table: latest vs previous report                  │
└─────────────────────────────────────────────────────────────┘
```

