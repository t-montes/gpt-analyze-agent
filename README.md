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

### Search Conversations

```bash
# Search by role and date
python main.py --role assistant --date-before '2023-01-01'

# Search by text
python main.py --text 'python' --role user

# Search by length
python main.py --role assistant --min-length 1000

# Complex search with export
python main.py --text 'AI' --role assistant --date-after '2023-01-01' --export
```

### Available Options

- `--text <query>` - Search for text in messages
- `--role <user|assistant>` - Filter by role
- `--date-before <date>` - Messages before date
- `--date-after <date>` - Messages after date
- `--min-length <n>` - Minimum text length
- `--max-length <n>` - Maximum text length
- `--export` - Export results to JSON

### Helper Functions

```python
from helpers import load_all_messages, search_messages, export_results

# Load all messages
messages = load_all_messages('data')

# Search
results = search_messages(
    messages,
    text_query='python',
    role='assistant',
    min_length=500
)

# Export
export_results(results, 'exports')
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

## 📝 Example: Combining Both Tools

```python
from helpers import load_all_messages, search_messages
from llm import GeminiLLM

# 1. Load ChatGPT conversations
messages = load_all_messages('data')

# 2. Find long assistant responses
long_responses = search_messages(
    messages,
    role='assistant',
    min_length=1000
)

# 3. Analyze with Gemini
llm = GeminiLLM()
result = llm.generate(
    prompt=f"Summarize these {len(long_responses)} responses in 3 bullet points",
    system_instruction="You are a data analyst",
    model='gemini-flash-latest'
)

print(result['response'])
```

## 🎯 Key Features

### ChatGPT Data Analysis
- Load 24,813 messages from 3,231 conversations
- Search by text, role, date, length
- Export results to JSON
- Fast and efficient

### Gemini LLM Module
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
# Test ChatGPT data loading
python main.py --role assistant --min-length 500 | head -20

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

