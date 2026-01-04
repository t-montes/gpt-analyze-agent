# ChatGPT Export Analysis & Gemini LLM Module

This project contains tools for analyzing ChatGPT export data and a comprehensive Gemini API wrapper.

## 📁 Project Structure

```
gpt-export/
├── data/                      # ChatGPT export data (conversations, images, etc.)
├── exports/                   # Search results output folder
├── venv/                      # Python virtual environment
│
├── helpers.py                 # Helper functions for reading ChatGPT data
├── main.py                    # CLI search interface for ChatGPT data
│
├── llm.py                     # Comprehensive Gemini API wrapper
├── llm.test.py               # Test suite: 18 full tests + quick mode (7 tests)
│
├── requirements.txt           # Python dependencies
├── README_LLM.md             # Detailed LLM documentation
├── USAGE_EXAMPLES.md         # LLM usage examples
└── .env                      # Environment variables (GEMINI_KEY)
```

## 🚀 Quick Start

### 1. Setup

```bash
# Virtual environment is already created
source venv/bin/activate

# Install dependencies (already installed)
pip install -r requirements.txt
```

### 2. Environment Variables

Create/edit `.env` file:
```
GEMINI_KEY=your_gemini_api_key_here
```

## 📊 ChatGPT Data Analysis

### Natural Language Query Interface

The main interface now uses natural language! Just ask what you want:

```bash
# Ask in plain English
python main.py "Show me my longest assistant responses from 2023"

# Search for specific topics
python main.py "What did I ask about Python?"

# Find conversations
python main.py "Find all conversations about machine learning"

# Filter by criteria
python main.py "Get assistant messages longer than 1000 characters"

# Recent messages
python main.py "Show me recent conversations from last year"

# Short queries get inline answers
python main.py "Show me 3 short messages about hello"
```

### How It Works

1. 🤖 **AI Agent** parses your natural language query
2. 🔍 **Smart Search** applies appropriate filters
3. 💾 **Auto Export** saves results to JSON
4. 💬 **Smart Answer** (if results < 10k tokens) generates an answer
5. 📁 **Always** shows the export file path at the end

### Programmatic Usage (Helper Functions)

If you want to use the helpers directly in your own scripts:

```python
from helpers import load_all_messages, search_messages, export_results

# Load all messages
messages = load_all_messages('data')

# Search with filters
results = search_messages(
    messages,
    text_query='python',
    role='assistant',
    min_length=500
)

# Export results
output_path = export_results(results, 'exports')
print(f"Saved to {output_path}")
```

## 🤖 Gemini LLM Module

### Quick Test

```bash
python quick_test.py
```

### Basic Usage

```python
from llm import GeminiLLM

llm = GeminiLLM()
result = llm.generate(
    prompt="What is 2+2?",
    model='gemini-flash-latest'
)

print(result['response'])
print(f"Tokens: {result['usage']}")
print(f"Time: {result['delays']['total']:.2f}s")
```

### Features

✅ **All Gemini API Features:**
- Basic prompts
- System instructions
- Conversation history
- Image/document support
- Structured JSON output
- Function calling
- Google Search (grounding)
- Code execution
- Configurable parameters (temperature, top-p, thinking level)
- Multiple models support
- Usage tracking (tokens)
- Timing metrics

### Run Tests

```bash
# Quick test (7 key features, ~30 seconds)
python llm.test.py --quick

# Full test suite (18 comprehensive tests)
python llm.test.py
```

## 📖 Documentation

- **[README_LLM.md](README_LLM.md)** - Detailed LLM module documentation
- **[USAGE_EXAMPLES.md](USAGE_EXAMPLES.md)** - 12+ practical examples

## 🔧 Requirements

```
python-dotenv>=1.0.0
google-genai>=1.0.0
```

## 📝 Examples

### Natural Language Query

The easiest way to query your data:

```bash
# Ask anything in plain English
python main.py "What are my most common topics from 2024?"
python main.py "Show me assistant responses about coding"
python main.py "Find my longest messages"
```

### Programmatic Analysis

For custom analysis, combine the helpers with LLM:

```python
from helpers import load_all_messages, search_messages
from llm import GeminiLLM

# 1. Load and search
messages = load_all_messages('data')
long_responses = search_messages(messages, role='assistant', min_length=1000)

# 2. Analyze with Gemini
llm = GeminiLLM()
result = llm.generate(
    prompt=f"Summarize these {len(long_responses)} responses in 3 bullet points",
    system_instruction="You are a data analyst",
    model='gemini-flash-latest'
)

print(result['response'])
```

## 🎯 Key Features

### 🧠 Agentic Query System (`main.py` + `agent.py`)
- **Complex queries** with OR/AND logic automatically handled
- **Keyword expansion** via internet search for abstract concepts
- **Multi-search** with automatic deduplication
- **Complete logging** of every agent step in JSON
- Ask questions in plain English
- Smart inline answers for small results (<10k tokens)
- Always exports to JSON with full path

**Examples:**
- "Messages about Python **or** JavaScript" → Multi-search
- "Personal topics" → Keyword expansion via Google Search
- Simple queries still work: "Find Python messages" → Direct search

### 📊 ChatGPT Data Analysis (`helpers.py`)
- Load 24,813 messages from 3,231 conversations
- Search by text, role, date, length
- Export results to JSON
- Fast and efficient

### 🤖 Gemini LLM Module (`llm.py`)
- Complete API wrapper with all features
- Automatic incompatibility checking
- Token and timing tracking
- Comprehensive test coverage
- Production-ready

## 📊 Stats

- **Messages loaded**: 24,813
- **Conversations**: 3,231
- **Test coverage**: 18 comprehensive tests
- **Features supported**: All Gemini API features
- **Incompatibilities handled**: 4 combinations validated

## 🔗 Resources

- [Gemini API Documentation](https://ai.google.dev/gemini-api/docs#python)
- [Google GenAI Python SDK](https://github.com/googleapis/python-genai)

## ⚠️ Important Notes

### Feature Incompatibilities

Some Gemini features cannot be used together:

| Feature | Cannot be used with |
|---------|-------------------|
| Structured Output | Code Execution, Function Calling |
| Code Execution | Structured Output, Function Calling |
| Function Calling | Structured Output, Code Execution, Grounding |
| Grounding | Function Calling |

The module automatically validates and raises `ValueError` for incompatible combinations.

## 🎉 Quick Verification

```bash
# Test natural language query interface
python main.py "Show me 3 short messages about hello"

# Test Gemini LLM (quick mode)
python llm.test.py --quick
```

Both should work without errors!

# LLM.py Usage Examples

Quick reference for common use cases.

## Setup

```bash
# Activate venv
source venv/bin/activate

# Or run directly
venv/bin/python your_script.py
```

## Import

```python
from llm import GeminiLLM
from google.genai import types
import json
```

## Examples

### 1. Simple Question

```python
llm = GeminiLLM()
result = llm.generate(prompt="What is Python?")
print(result['response'])
```

### 2. With Parameters

```python
result = llm.generate(
    prompt="Write a haiku about coding",
    temperature=1.2,
    max_output_tokens=100,
    thinking_level='high',
    model='gemini-3-flash-preview'
)
```

### 3. Structured Output (JSON)

```python
schema = types.Schema(
    type=types.Type.OBJECT,
    required=["title", "tags"],
    properties={
        "title": types.Schema(type=types.Type.STRING),
        "tags": types.Schema(
            type=types.Type.ARRAY,
            items=types.Schema(type=types.Type.STRING)
        ),
        "rating": types.Schema(type=types.Type.INTEGER),
    }
)

result = llm.generate(
    prompt="Create a blog post metadata about AI",
    structured_output=schema,
    model='gemini-3-flash-preview'
)

data = json.loads(result['response'])
print(f"Title: {data['title']}")
print(f"Tags: {', '.join(data['tags'])}")
```

### 4. Function Calling

```python
functions = [
    types.FunctionDeclaration(
        name="send_email",
        description="Send an email to a recipient",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            required=["to", "subject", "body"],
            properties={
                "to": types.Schema(type=types.Type.STRING),
                "subject": types.Schema(type=types.Type.STRING),
                "body": types.Schema(type=types.Type.STRING),
            }
        )
    ),
    types.FunctionDeclaration(
        name="get_calendar",
        description="Get calendar events",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            required=["date"],
            properties={
                "date": types.Schema(type=types.Type.STRING),
            }
        )
    ),
]

result = llm.generate(
    prompt="Send an email to john@example.com about tomorrow's meeting",
    function_declarations=functions,
    model='gemini-3-flash-preview'
)

if result['response']['type'] == 'function_calls':
    for call in result['response']['function_calls']:
        print(f"Call {call['name']} with {call['args']}")
        # Execute your actual function here
```

### 5. Google Search (Real-time Info)

```python
result = llm.generate(
    prompt="What are the top 3 AI companies in 2026 and their latest products?",
    enable_grounding=True,
    model='gemini-3-flash-preview'
)
print(result['response'])
```

### 6. Code Execution

```python
result = llm.generate(
    prompt="Calculate the sum of squares from 1 to 100 using Python",
    enable_code_execution=True,
    model='gemini-3-flash-preview'
)

# Response is a list of parts
for part in result['response']:
    if part['type'] == 'code':
        print(f"Code: {part['content']}")
    elif part['type'] == 'code_result':
        print(f"Result: {part['content']}")
    elif part['type'] == 'text':
        print(f"Text: {part['content']}")
```

### 7. Multi-turn Conversation

```python
history = []

# Turn 1
result = llm.generate(
    prompt="My favorite color is blue",
    history=history
)
history.append({'role': 'user', 'text': 'My favorite color is blue'})
history.append({'role': 'assistant', 'text': result['response']})

# Turn 2
result = llm.generate(
    prompt="What did I just tell you?",
    history=history
)
print(result['response'])  # Should mention blue
```

### 8. With Images

```python
result = llm.generate(
    prompt="What's in this image? Describe it in detail.",
    images=['photo.jpg', 'diagram.png'],
    model='gemini-flash-latest'
)
print(result['response'])
```

### 9. With Documents

```python
result = llm.generate(
    prompt="Summarize this document in 3 bullet points",
    documents=['report.pdf'],
    model='gemini-flash-latest'
)
print(result['response'])
```

### 10. System Instruction + History

```python
result = llm.generate(
    prompt="What should I do next?",
    system_instruction="You are a helpful productivity coach. Be encouraging but concise.",
    history=[
        {'role': 'user', 'text': 'I finished my morning tasks'},
        {'role': 'assistant', 'text': 'Great job! What are your afternoon goals?'},
        {'role': 'user', 'text': 'I need to work on my project'},
    ],
    model='gemini-flash-latest'
)
```

### 11. Complex Schema Example

```python
schema = types.Schema(
    type=types.Type.OBJECT,
    required=["users", "metadata"],
    properties={
        "users": types.Schema(
            type=types.Type.ARRAY,
            items=types.Schema(
                type=types.Type.OBJECT,
                required=["name", "role"],
                properties={
                    "name": types.Schema(type=types.Type.STRING),
                    "role": types.Schema(
                        type=types.Type.STRING,
                        enum=["admin", "user", "guest"]
                    ),
                    "active": types.Schema(type=types.Type.BOOLEAN),
                }
            )
        ),
        "metadata": types.Schema(
            type=types.Type.OBJECT,
            properties={
                "total": types.Schema(type=types.Type.INTEGER),
                "timestamp": types.Schema(type=types.Type.STRING),
            }
        ),
    }
)

result = llm.generate(
    prompt="Generate a sample user database with 3 users",
    structured_output=schema,
    model='gemini-3-flash-preview'
)
```

### 12. Tracking Usage

```python
result = llm.generate(prompt="Hello")

print(f"Input tokens: {result['usage']['input_tokens']}")
print(f"Output tokens: {result['usage']['output_tokens']}")
print(f"Thinking tokens: {result['usage']['thinking_tokens']}")
print(f"Total time: {result['delays']['total']:.2f}s")
print(f"API call time: {result['delays']['api_call']:.2f}s")
```

## Valid Feature Combinations

✅ **These work together:**
- Structured Output + Grounding
- Code Execution + Grounding
- System Instruction + History + Any feature
- Temperature/Top-p/Thinking + Any feature
- Images/Documents + Any feature

❌ **These don't work together:**
- Structured Output + Code Execution
- Structured Output + Function Calling
- Code Execution + Function Calling
- Function Calling + Grounding

## Model Selection Guide

| Model | Best For | Speed | Cost |
|-------|----------|-------|------|
| `gemini-flash-latest` | General use, balanced | Fast | Low |
| `gemini-flash-lite-latest` | High-frequency tasks | Fastest | Lowest |
| `gemini-3-flash-preview` | Advanced features | Fast | Medium |
| `gemini-3-pro-preview` | Complex reasoning | Slower | Higher |

## Tips

1. **Use thinking levels** for math/reasoning tasks
2. **Enable grounding** for current events or facts
3. **Use structured output** when you need reliable JSON
4. **Use function calling** for tool integration
5. **Use code execution** for calculations/data processing
6. **Set temperature high** (1.0-2.0) for creative tasks
7. **Set temperature low** (0.0-0.5) for factual tasks

# Natural Language Query Examples

## How to Use

```bash
python main.py "your natural language query here"
```

## Example Queries

### 1. Search by Topic

```bash
python main.py "Find all messages about Python"
python main.py "What did I ask about machine learning?"
python main.py "Show me conversations about AI"
```

### 2. Filter by Role

```bash
python main.py "Show me my longest messages"
python main.py "Find assistant responses about coding"
python main.py "Get my questions from 2023"
```

### 3. Filter by Date

```bash
python main.py "Show me messages from 2023"
python main.py "Find recent conversations from last year"
python main.py "What did the assistant say before January 2024?"
```

### 4. Filter by Length

```bash
python main.py "Find my longest messages"
python main.py "Show me short assistant responses"
python main.py "Get messages longer than 1000 characters"
```

### 5. Combined Filters

```bash
python main.py "Show me long assistant responses about Python from 2023"
python main.py "Find short user messages about AI"
python main.py "Get recent long conversations"
```

## Output Format

The exported JSON includes comprehensive metadata for debugging:

```json
{
  "metadata": {
    "export_timestamp": "2026-01-02T16:11:59.571328",
    "original_query": "Find 2 short messages about hello",
    "parsed_query": {
      "search_params": {
        "text_query": "hello",
        "role": "both",
        "date_before": "null",
        "date_after": "null",
        "min_length": 0,
        "max_length": 50
      },
      "user_question": "Find 2 short messages about hello"
    },
    "applied_filters": {
      "text_query": "hello",
      "max_length": 50
    },
    "statistics": {
      "total_messages_searched": 24813,
      "total_conversations": 3231,
      "results_found": 4,
      "results_by_role": {
        "user": 3,
        "assistant": 1
      },
      "date_range": {
        "earliest": "2024-01-15 21:48:59.597848",
        "latest": "2025-12-02 17:54:03.753000"
      },
      "length_stats": {
        "min": 6,
        "max": 34,
        "average": 14
      }
    }
  },
  "results": [
    {
      "conversation_id": "...",
      "conversation_title": "...",
      "message_id": "...",
      "role": "user",
      "text": "...",
      "create_time": 1764716043.753,
      "update_time": null,
      "conversation_create_time": 1764716044.323197,
      "conversation_update_time": 1764716128.287697
    }
  ]
}
```

## Metadata Fields

### `metadata.original_query`
The exact query you typed

### `metadata.parsed_query`
How the AI agent understood your query:
- `search_params`: All possible parameters extracted
- `user_question`: The core question you're asking

### `metadata.applied_filters`
The actual filters that were applied (null values removed)

### `metadata.statistics`
Useful stats about the search:
- Total messages/conversations searched
- Results found
- Breakdown by role
- Date range of results
- Length statistics (min, max, average)

## Behavior

### Small Results (<10k tokens)
- Generates an inline answer using AI
- Exports to JSON
- Shows full path at the end

### Large Results (≥10k tokens)
- Skips inline answer
- Exports to JSON
- Shows full path at the end

### Always
- Exports results with full metadata
- Shows the export path: `📁 Results saved at: /full/path/to/file.json`

## Tips

1. **Be natural**: The AI understands conversational queries
2. **Be specific**: More details = better filtering
3. **Check metadata**: Use the exported JSON to debug filters
4. **Iterate**: Refine your query based on the results

## Debugging

If results aren't what you expected, check the exported JSON:

1. Look at `metadata.parsed_query` - Did the AI understand correctly?
2. Check `metadata.applied_filters` - Are the right filters applied?
3. Review `metadata.statistics` - Do the numbers make sense?
4. Adjust your query and try again!

# Agentic Query System

## Overview

The system now includes a full **agentic AI** that can handle complex queries with OR/AND logic, keyword expansion, internet searches, and automatic deduplication.

## How It Works

### 1. Query Detection

The system automatically detects if your query is complex:

**Simple Queries** (Direct search):
- "Find messages about Python"
- "Show me my longest messages"
- "Get assistant responses from 2023"

**Complex Queries** (Agentic system):
- "Messages about Python **or** JavaScript"
- "Everything **related to** coding **and** development"
- "Give me all questions I made about **personal topics**"
- "Find **similar** conversations"

### 2. Agent Strategies

The agent uses three strategies based on your query:

#### A. **Single Search** (Simple, direct queries)
One search with specific filters.

#### B. **Multi Search** (OR/AND logic)
Multiple searches that are merged:
- "Python or JavaScript" → Search 1: Python + Search 2: JavaScript
- "Questions about AI or ML" → Search 1: AI + Search 2: ML
- Results are deduplicated automatically

#### C. **Keyword Expansion** (Abstract concepts)
Uses Google Search to find related keywords:
- "Personal topics" → Searches for: family, relationships, emotions, privacy, etc.
- "Coding topics" → Searches for: programming, development, debugging, etc.
- Creates multiple searches from keywords
- Internet search finds current, relevant terms

### 3. Deduplication

- Tracks all message IDs seen across searches
- Never returns duplicate messages
- Logs: `duplicates_skipped` count for each search

### 4. Complete Logging

**Every single step** is logged in the exported JSON:

```json
{
  "metadata": {
    "mode": "agentic",
    "agent_logs": [
      {
        "timestamp": "2026-01-02T16:22:50.229762",
        "step": "Agent Started",
        "details": "Query: Give me all messages about Python or JavaScript"
      },
      {
        "timestamp": "2026-01-02T16:22:50.229795",
        "step": "Planning Strategy",
        "details": "Analyzing query..."
      },
      {
        "timestamp": "2026-01-02T16:22:53.079973",
        "step": "Strategy Decided",
        "details": {
          "strategy": "multi_search",
          "reasoning": "...",
          "needs_keywords": false,
          "num_searches": 2
        }
      },
      {
        "step": "Search 1",
        "details": {
          "description": "Find messages mentioning Python",
          "filters": {"text_query": "Python", "role": "both"}
        }
      },
      {
        "step": "Search 1 Results",
        "details": {
          "total_found": 2544,
          "new_unique": 2515,
          "duplicates_skipped": 29
        }
      },
      // ... more steps
    ],
    "agent_plan": {
      "strategy": "multi_search",
      "reasoning": "...",
      "searches": [...]
    },
    "deduplication": {
      "total_seen": 2727,
      "unique_results": 2727
    }
  }
}
```

## Example Queries & Behavior

### Example 1: OR Logic
```bash
python main.py "Messages about Python or JavaScript"
```

**Agent Process:**
1. Detects OR logic
2. Plans: `multi_search` strategy
3. Executes: Search 1 (Python) + Search 2 (JavaScript)
4. Deduplicates: Removes messages containing both
5. Returns: All unique messages

**Output:**
- Found 2544 Python messages
- Found 283 JavaScript messages
- Skipped 71 duplicates (messages mentioning both)
- Total: 2727 unique messages

### Example 2: Keyword Expansion
```bash
python main.py "Give me all my questions about personal topics"
```

**Agent Process:**
1. Detects abstract concept "personal topics"
2. Plans: `keyword_expansion` strategy with `needs_keywords=true`
3. Searches internet for related keywords
4. Generates keywords: family, relationships, emotions, privacy, health, etc.
5. Executes 10 searches (one per keyword)
6. Deduplicates all results

**Internet Search Example:**
```
Keywords found: family, relationships, emotions, privacy, feelings,
personal life, mental health, physical health, finances, career,
hobbies, interests, beliefs, values
```

### Example 3: Combined Filters
```bash
python main.py "Long messages about Python or JavaScript from 2024"
```

**Agent Process:**
1. Detects OR + length + date filters
2. Plans: `multi_search` with filters
3. Search 1: Python + min_length=500 + date filters
4. Search 2: JavaScript + min_length=500 + date filters
5. Merges and deduplicates

## Debugging with Logs

The exported JSON includes **complete transparency**:

### Check Strategy Decision
```json
"agent_logs": [
  {
    "step": "Strategy Decided",
    "details": {
      "strategy": "multi_search",
      "reasoning": "The user is searching for two distinct programming languages..."
    }
  }
]
```

### Check Each Search
```json
{
  "step": "Search 1",
  "details": {
    "description": "Find messages mentioning Python",
    "filters": {"text_query": "Python", "role": "both"}
  }
},
{
  "step": "Search 1 Results",
  "details": {
    "total_found": 2544,
    "new_unique": 2515,
    "duplicates_skipped": 29
  }
}
```

### Check Deduplication
```json
"deduplication": {
  "total_seen": 2727,
  "unique_results": 2727
}
```

### Check Keywords (if expanded)
```json
{
  "step": "Keywords Found",
  "details": "Keywords: family, relationships..."
},
{
  "step": "Keywords Extracted",
  "details": {
    "count": 14,
    "keywords": ["family", "relationships", ...]
  }
},
{
  "step": "Searches Expanded",
  "details": "Created 10 searches from keywords"
}
```

## Advantages

1. **No Duplicates**: Automatic deduplication across all searches
2. **OR Logic**: Natural "Python or JavaScript" queries work
3. **AND Logic**: "About Python and long messages" applies all filters
4. **Keyword Discovery**: Internet search finds related terms you didn't think of
5. **Complete Logging**: Every step is recorded for debugging
6. **Smart Planning**: Agent chooses the best strategy automatically

## System Logs in Console

During execution, you see abbreviated logs:
```
🧠 Complex query detected - Using agentic system
   📝 Agent Started: Query: ...
   📝 Planning Strategy: Analyzing query...
   📝 Strategy Decided: {'strategy': 'multi_search', ...
   📝 Search 1: {'description': 'Find messages mentioning Python', ...
   📝 Search 1 Results: {'total_found': 2544, 'new_unique': 2515, ...
   📝 Search 2: ...
   📝 All Searches Complete: {'total_searches': 2, ...
   📝 Agent Complete: Processed 12 steps
```

## Tips

1. **Use natural language**: The agent understands conversational queries
2. **Be specific or abstract**: Both work! "Python" or "programming topics"
3. **Use OR**: "This or that" automatically triggers multi-search
4. **Use concepts**: "Personal", "technical", "creative" trigger keyword expansion
5. **Check the logs**: The JSON file shows exactly what the agent did

## Comparison: Simple vs Agentic

| Feature | Simple Mode | Agentic Mode |
|---------|-------------|--------------|
| Query Type | Direct, single topic | OR/AND, abstract concepts |
| Searches | 1 search | Multiple searches |
| Deduplication | N/A | Automatic |
| Keywords | Manual | Auto-generated via internet |
| Logging | Basic filters | Complete step-by-step |
| Use Case | "Find Python messages" | "Find Python or JS", "Personal topics" |

## Files

- `agent.py` - The agentic query system
- `main.py` - Entry point (detects simple vs complex)
- `helpers.py` - Search functions
- `llm.py` - Gemini API wrapper

All logs and metadata are exported to `exports/results_TIMESTAMP.json`!

