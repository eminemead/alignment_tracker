# Feishu Meeting Reviewer - Data Flow Overview

This repository implements a **Feishu Meeting Reviewer** system that analyzes meeting transcripts using Large Language Models (LLMs) to classify, rate, and summarize meetings from NIO's sales team collaboration platform.

## 📊 Data Flow Architecture

### 1. Data Source 📥
- **Location**: StarRocks database table `feishu_onvo_team_meeting_info_1d_a`
- **Content**: Chinese meeting transcripts and metadata from Feishu
- **Volume**: ~1,556 total meeting records
- **Key Fields**:
  - `meeting_id`: Unique meeting identifier
  - `meeting_name`: Meeting title
  - `start_time`/`end_time`: Meeting timestamps
  - `meeting_summary`: Main transcript content (Chinese text)
  - `quality_rate`: Existing quality assessment
  - `team_leader_email`, `organizer_department`, `zone`: Metadata

### 2. Data Exploration 🔍
**Script**: `explore_schema.py`
- Connects to StarRocks database using psycopg2
- Examines table schema and retrieves sample data
- Identifies text fields suitable for LLM analysis
- Validates database connection and data structure

### 3. Data Filtering 🔧
**Script**: `filter_usable_entries.py`
- **Input**: Raw StarRocks data (~1,556 meetings)
- **Filtering Criteria**:
  - `meeting_summary` field exists and is not empty
  - Text length ≥ 200 characters
  - Meeting duration ≥ 5 minutes
  - Contains significant Chinese characters (≥10% of content)
- **Output**: `usable_meetings.csv` (1,123 meetings, 72.2% of total)
- **Exclusions**: 433 meetings (27.8%) that don't meet quality thresholds

### 4. LLM Analysis Pipeline 🤖
**Scripts**: `meeting_analyzer.py` + `batch_process.py`

For each filtered meeting, runs three DSPy-powered analysis modules:

#### MeetingClassifier
- **Task**: Categorize meeting type
- **Input**: Full meeting transcript
- **Output**: Meeting type classification
- **Examples**: "daily standup", "product review", "strategy discussion", "sales training"

#### MeetingRater
- **Task**: Score meeting quality across multiple dimensions
- **Input**: Full meeting transcript
- **Output**: Quality scores (1-5 scale)
- **Dimensions**:
  - `engagement`: Participant involvement level
  - `clarity`: Communication clarity
  - `action_items`: Clear next steps defined
  - `overall`: Overall meeting effectiveness

#### MeetingSummarizer
- **Task**: Extract key insights and create concise summary
- **Input**: Full meeting transcript
- **Output**:
  - `key_insights`: Critical points and takeaways
  - `summary`: Brief overview of meeting content

### 5. Batch Processing ⚡
**Script**: `batch_process.py`
- **Input**: `usable_meetings.csv` (1,123 meetings)
- **Processing**:
  - Loads filtered meeting data
  - Iterates through each meeting
  - Calls LLM analysis pipeline for each
  - Implements rate limiting (1 request/second)
  - Error handling and logging
- **API Configuration**:
  - Priority: Anthropic → OpenRouter → OpenAI
  - Current model: `minimax/minimax-m2:free` via OpenRouter
  - Fallback support for multiple providers

### 6. Results Storage 💾
**Output**: `meeting_analysis_results.json`
**Structure**:
```json
[
  {
    "meeting_id": "7534198686461493250",
    "original_data": {
      "meeting_name": "天空乐道-晨会",
      "start_time": "2025-08-03 11:48:18",
      "meeting_summary": "...",
      "zone": "青松战区",
      ...
    },
    "analysis": {
      "type": "daily_standup",
      "ratings": {
        "engagement": 4,
        "clarity": 3,
        "action_items": 5,
        "overall": 4
      },
      "insights": {
        "key_insights": "Sales targets increased 15%, new product features discussed...",
        "summary": "Morning standup focused on sales performance review..."
      }
    }
  }
]
```

## 🔄 Complete Workflow

```
StarRocks Database
    ↓ (1,556 meetings)
Data Exploration
    ↓ (schema validation)
Data Filtering
    ↓ (1,123 usable meetings → CSV)
LLM Batch Processing
    ↓ (analysis pipeline per meeting)
Results JSON
    ↓ (analyzed meetings with ratings)
Analysis & Insights
```

## 🛠 Technical Stack

- **Database**: StarRocks (MySQL-compatible)
- **Language**: Python 3.9+
- **Data Processing**: pandas, SQLAlchemy
- **LLM Framework**: DSPy
- **API Providers**: OpenRouter (primary), Anthropic, OpenAI
- **Configuration**: Environment variables (.env)

## 📋 Usage Instructions

1. **Setup**: `pip install -r requirements.txt`
2. **Configure**: Copy `.env.example` to `.env` and add API keys
3. **Explore**: `python explore_schema.py`
4. **Filter**: `python filter_usable_entries.py`
5. **Analyze**: `python batch_process.py`
6. **Review**: Analyze `meeting_analysis_results.json`

## 🎯 Key Metrics

- **Data Quality**: 72% of meetings meet analysis criteria
- **Processing Rate**: ~1 meeting/second (rate limited)
- **Analysis Depth**: 3 analysis dimensions per meeting
- **Language Support**: Chinese text processing
- **Scalability**: Batch processing for large datasets

## 🔒 Security & Configuration

- Sensitive credentials stored in `.env` (gitignored)
- API keys for Anthropic/OpenRouter/OpenAI
- Database credentials for StarRocks access
- Rate limiting to respect API quotas
- Error handling for API failures

This system enables automated quality assessment and insight extraction from team meetings, providing valuable analytics for improving meeting effectiveness and team productivity.
