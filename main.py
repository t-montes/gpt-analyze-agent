#!/usr/bin/env python3
"""
Natural language interface for ChatGPT export data with agentic capabilities
"""
import sys
import json
from datetime import datetime
from pathlib import Path
from llm import GeminiLLM
from google.genai import types
from helpers import load_all_messages, timestamp_to_datetime
from agent import QueryAgent


def estimate_tokens(text: str) -> int:
    """Rough token estimation (1 token ≈ 4 characters)"""
    return len(text) // 4


def is_complex_query(query: str, llm: GeminiLLM) -> dict:
    """
    Use LLM to dynamically determine if query needs agentic processing.
    Returns: {'is_complex': bool, 'reasoning': str}
    """
    
    system_instruction = """You are a query complexity analyzer.
Determine if a query needs the agentic system or can use simple search.

Agentic system is needed for:
- OR logic: "Python or JavaScript", "this or that"
- Multiple topics with OR/AND: "X and Y", "about A or B"
- Abstract concepts needing keyword expansion: "personal topics", "technical stuff"
- "Everything about X", "all things related to Y"

Simple search is fine for:
- Single topic: "Python messages", "find JavaScript"
- Clear single filter: "long messages", "from 2023"
- Single specific topic even with filters: "long Python messages from 2023"

Respond in exactly this format:
COMPLEX: [true/false]
REASONING: [one sentence explanation]"""
    
    try:
        result = llm.generate(
            prompt=f"Analyze this query: '{query}'",
            system_instruction=system_instruction,
            model='gemini-flash-latest',
            max_output_tokens=150,
            temperature=0
        )
        
        response_text = result.get('response', '')
        
        # Parse the response
        is_complex = False
        reasoning = ''
        
        for line in response_text.split('\n'):
            line = line.strip()
            if line.upper().startswith('COMPLEX:'):
                is_complex_str = line.split(':', 1)[1].strip().lower()
                is_complex = 'true' in is_complex_str or 'yes' in is_complex_str
            elif line.upper().startswith('REASONING:'):
                reasoning = line.split(':', 1)[1].strip()
        
        # Fallback: check if response contains indicators
        if not reasoning:
            response_lower = response_text.lower()
            if 'complex' in response_lower and 'true' in response_lower:
                is_complex = True
                reasoning = 'Query requires agentic processing'
            elif 'simple' in response_lower or 'false' in response_lower:
                is_complex = False
                reasoning = 'Query can use simple search'
            else:
                reasoning = 'Default to simple search'
        
        return {
            'is_complex': is_complex,
            'reasoning': reasoning
        }
        
    except Exception as e:
        # If anything fails, default to simple search
        return {
            'is_complex': False,
            'reasoning': f'Classification error, using simple search as fallback'
        }


def parse_nl_query(query: str, llm: GeminiLLM) -> dict:
    """Use LLM to parse natural language query into search parameters"""
    
    schema = types.Schema(
        type=types.Type.OBJECT,
        required=["search_params", "user_question"],
        properties={
            "search_params": types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "text_query": types.Schema(
                        type=types.Type.STRING,
                        description="Text to search for in messages, null if not specified"
                    ),
                    "role": types.Schema(
                        type=types.Type.STRING,
                        enum=["user", "assistant", "both"],
                        description="Filter by role: user, assistant, or both"
                    ),
                    "date_before": types.Schema(
                        type=types.Type.STRING,
                        description="ISO date string (YYYY-MM-DD) for messages before this date, null if not specified"
                    ),
                    "date_after": types.Schema(
                        type=types.Type.STRING,
                        description="ISO date string (YYYY-MM-DD) for messages after this date, null if not specified"
                    ),
                    "min_length": types.Schema(
                        type=types.Type.INTEGER,
                        description="Minimum character length, null if not specified"
                    ),
                    "max_length": types.Schema(
                        type=types.Type.INTEGER,
                        description="Maximum character length, null if not specified"
                    ),
                }
            ),
            "user_question": types.Schema(
                type=types.Type.STRING,
                description="The actual question the user wants answered about the data"
            ),
        }
    )
    
    system_instruction = """You are a query parser for ChatGPT conversation exports.
Parse the user's natural language query into search parameters.

Guidelines:
- If user asks for "my" messages, set role to "user"
- If user asks for "assistant" or "ChatGPT" messages, set role to "assistant"
- If no role specified, set to "both"
- Parse dates in YYYY-MM-DD format
- Understand terms like "longest", "shortest", "recent", "old", etc.
- Extract the core question they want answered about the results

Examples:
"Show me my longest messages from 2023" -> role: user, date_after: 2023-01-01, date_before: 2024-01-01, min_length: 500
"What did the assistant say about Python?" -> role: assistant, text_query: "Python"
"Find recent conversations about AI" -> text_query: "AI", date_after: (recent date)
"""
    
    result = llm.generate(
        prompt=f"Parse this query: {query}",
        structured_output=schema,
        system_instruction=system_instruction,
        model='gemini-3-flash-preview'
    )
    
    return json.loads(result['response'])


def export_results_with_metadata(
    results: list,
    original_query: str,
    metadata: dict,
    output_dir: str = 'exports'
) -> str:
    """
    Export search results with full metadata to JSON file.
    Returns the path to the exported file.
    """
    Path(output_dir).mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = f'{output_dir}/results_{timestamp}.json'
    
    export_data = {
        'metadata': {
            'export_timestamp': datetime.now().isoformat(),
            'original_query': original_query,
            **metadata
        },
        'results': results
    }
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(export_data, f, indent=2, ensure_ascii=False)
    
    return output_file


def format_date(date_str: str) -> datetime:
    """Convert ISO date string to datetime"""
    if not date_str or date_str == "null":
        return None
    try:
        return datetime.fromisoformat(date_str)
    except:
        return None


def format_message_for_llm(msg: dict) -> str:
    """Format a message for LLM context"""
    role = msg['role'].upper()
    time = timestamp_to_datetime(msg.get('create_time'))
    time_str = time.strftime('%Y-%m-%d') if time else 'Unknown date'
    title = msg.get('conversation_title', 'Untitled')
    text = msg['text'][:500] + ('...' if len(msg['text']) > 500 else '')
    
    return f"[{role}] {time_str} - {title}\n{text}\n"


def answer_with_data(query: str, results: list, llm: GeminiLLM) -> str:
    """Use LLM to answer the user's question with the search results"""
    
    # Format results for context
    context_parts = []
    context_parts.append(f"Total messages found: {len(results)}\n")
    
    # Add sample messages
    for i, msg in enumerate(results[:20], 1):  # Limit to first 20
        context_parts.append(f"\n--- Message {i} ---")
        context_parts.append(format_message_for_llm(msg))
    
    if len(results) > 20:
        context_parts.append(f"\n... and {len(results) - 20} more messages")
    
    context = '\n'.join(context_parts)
    
    system_instruction = """You are a helpful assistant analyzing ChatGPT conversation exports.
Answer the user's question based on the search results provided.
Be concise but informative.
If patterns emerge, mention them.
Include relevant statistics (counts, dates, etc.)."""
    
    result = llm.generate(
        prompt=f"Based on these search results:\n\n{context}\n\nAnswer this question: {query}",
        system_instruction=system_instruction,
        model='gemini-flash-latest',
        max_output_tokens=2048
    )
    
    return result['response']


def main():
    """Main natural language query interface"""
    
    if len(sys.argv) < 2:
        print("Agentic Natural Language ChatGPT Export Query Interface")
        print("=" * 80)
        print("\nUsage: python main.py \"your natural language query\"\n")
        print("Simple Examples:")
        print('  python main.py "Show me my longest assistant responses from 2023"')
        print('  python main.py "What did I ask about Python?"')
        print('  python main.py "Find all conversations about machine learning"')
        print("\nComplex/Agentic Examples (OR/AND logic, keyword expansion):")
        print('  python main.py "Messages about Python or JavaScript"')
        print('  python main.py "Give me all questions I made about personal topics"')
        print('  python main.py "Find messages related to coding and development"')
        print('  python main.py "Everything about AI or machine learning"')
        print("\n" + "=" * 80)
        return
    
    # Get query from arguments
    query = ' '.join(sys.argv[1:])
    
    print("\n" + "=" * 80)
    print("📝 NATURAL LANGUAGE QUERY")
    print("=" * 80)
    print(f"Query: {query}\n")
    
    # Initialize LLM
    print("🤖 Initializing AI system...")
    llm = GeminiLLM()
    
    # Load messages
    print("📂 Loading ChatGPT export data...")
    messages = load_all_messages('data')
    print(f"✓ Loaded {len(messages)} messages from {len(set(m['conversation_id'] for m in messages if m.get('conversation_id')))} conversations\n")
    
    # Determine if query is complex and needs agentic processing
    print("🔍 Analyzing query complexity...")
    complexity = is_complex_query(query, llm)
    use_agent = complexity['is_complex']
    
    print(f"{'🧠' if use_agent else '⚡'} Query classified as: {'Complex (Agentic)' if use_agent else 'Simple (Direct)'}")
    print(f"   Reasoning: {complexity['reasoning']}\n")
    
    if use_agent:
        print("=" * 80)
        
        # Initialize agent
        agent = QueryAgent(messages, llm)
        
        # Run agentic query
        agent_result = agent.query(query)
        
        results = agent_result['results']
        analysis = agent_result['analysis']
        agent_logs = agent_result['logs']
        agent_plan = agent_result['plan']
        dedup_info = agent_result['deduplication']
        
        print("\n" + "=" * 80)
        print(f"✓ Agent completed: {len(agent_logs)} steps, {len(results)} unique results\n")
        
        # Export with agent metadata
        print("💾 Exporting results with agent logs...")
        output_file = export_results_with_metadata(
            results=results,
            original_query=query,
            metadata={
                'mode': 'agentic',
                'complexity_analysis': complexity,
                'agent_logs': agent_logs,
                'agent_plan': agent_plan,
                'deduplication': dedup_info,
                'statistics': analysis,
            },
            output_dir='exports'
        )
        full_path = str(Path(output_file).absolute())
        print(f"✓ Exported to {output_file}\n")
        
        user_question = query
        
    else:
        print("=" * 80)
        
        # Parse query
        try:
            parsed = parse_nl_query(query, llm)
            search_params = parsed['search_params']
            user_question = parsed['user_question']
            
            print(f"\n✓ Understood query")
            print(f"  Question: {user_question}")
            print(f"  Parameters: {json.dumps({k: v for k, v in search_params.items() if v and v != 'null' and v != 'both'}, indent=2)}\n")
        except Exception as e:
            print(f"❌ Error parsing query: {e}")
            return
        
        # Apply filters (simple mode - original code)
        from helpers import search_messages
        
        def clean_param(value):
            if not value or value == 'null' or str(value).startswith(':null') or str(value).startswith('>'):
                return None
            return value
        
        role = search_params.get('role')
        if role == 'both' or not role:
            role = None
        
        applied_filters = {
            'text_query': clean_param(search_params.get('text_query')),
            'role': role,
            'date_before': clean_param(search_params.get('date_before')),
            'date_after': clean_param(search_params.get('date_after')),
            'min_length': clean_param(search_params.get('min_length')),
            'max_length': clean_param(search_params.get('max_length')),
        }
        applied_filters = {k: v for k, v in applied_filters.items() if v is not None}
        
        results = search_messages(
            messages,
            text_query=applied_filters.get('text_query'),
            role=applied_filters.get('role'),
            date_before=format_date(applied_filters.get('date_before')),
            date_after=format_date(applied_filters.get('date_after')),
            min_length=applied_filters.get('min_length'),
            max_length=applied_filters.get('max_length'),
        )
        
        print(f"✓ Found {len(results)} matching messages\n")
        
        # Gather statistics
        stats = {
            'total_messages_searched': len(messages),
            'total_conversations': len(set(m['conversation_id'] for m in messages if m.get('conversation_id'))),
            'results_found': len(results),
            'results_by_role': {
                'user': sum(1 for r in results if r['role'] == 'user'),
                'assistant': sum(1 for r in results if r['role'] == 'assistant'),
            },
            'date_range': {
                'earliest': str(min([timestamp_to_datetime(r.get('create_time')) for r in results if r.get('create_time')], default=None)),
                'latest': str(max([timestamp_to_datetime(r.get('create_time')) for r in results if r.get('create_time')], default=None)),
            } if results else None,
            'length_stats': {
                'min': min([len(r['text']) for r in results], default=0),
                'max': max([len(r['text']) for r in results], default=0),
                'average': sum([len(r['text']) for r in results]) // len(results) if results else 0,
            } if results else None,
        }
        
        # Export with simple metadata
        print("💾 Exporting results...")
        output_file = export_results_with_metadata(
            results=results,
            original_query=query,
            metadata={
                'mode': 'simple',
                'complexity_analysis': complexity,
                'parsed_query': parsed,
                'applied_filters': applied_filters,
                'statistics': stats,
            },
            output_dir='exports'
        )
        full_path = str(Path(output_file).absolute())
        print(f"✓ Exported to {output_file}\n")
    
    # Estimate tokens in results
    total_text = json.dumps([{
        'role': m['role'],
        'text': m['text'],
        'title': m.get('conversation_title'),
        'date': str(timestamp_to_datetime(m.get('create_time')))
    } for m in results])
    estimated_tokens = estimate_tokens(total_text)
    
    print(f"📊 Results size: ~{estimated_tokens:,} tokens\n")
    
    # Answer question if results are small enough
    if estimated_tokens < 10000 and len(results) > 0:
        print("💬 Generating answer...")
        print("=" * 80)
        try:
            answer = answer_with_data(user_question, results, llm)
            print(answer)
            print("=" * 80)
        except Exception as e:
            print(f"⚠️  Could not generate answer: {e}")
            print("=" * 80)
    elif len(results) > 0:
        print("ℹ️  Results too large for inline answer (>10k tokens)")
        print("   View the full results in the exported JSON file")
    else:
        print("ℹ️  No results found matching your query")
    
    # Always print export path at the end
    print(f"\n📁 Results saved at: {full_path}")
    print()


if __name__ == '__main__':
    main()
