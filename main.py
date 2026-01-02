#!/usr/bin/env python3
"""
Main search interface for ChatGPT export data
"""
import sys
from datetime import datetime
from helpers import load_all_messages, search_messages, export_results


def parse_date(date_str: str) -> datetime:
    """Parse date string in various formats"""
    formats = [
        '%Y-%m-%d',
        '%Y-%m-%d %H:%M:%S',
        '%B %Y',  # e.g., "January 2023"
        '%b %Y',  # e.g., "Jan 2023"
    ]
    
    for fmt in formats:
        try:
            if fmt in ['%B %Y', '%b %Y']:
                # For month-year only, set to first day of month
                dt = datetime.strptime(date_str, fmt)
                return dt.replace(day=1)
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    
    raise ValueError(f"Could not parse date: {date_str}")


def main():
    """Main search function"""
    print("Loading messages...")
    messages = load_all_messages('data')
    print(f"Loaded {len(messages)} messages from {len(set(m['conversation_id'] for m in messages if m.get('conversation_id')))} conversations\n")
    
    if len(sys.argv) < 2:
        print("Usage examples:")
        print("  python3 main.py --role assistant --date-before '2023-01-01'")
        print("  python3 main.py --text 'python' --role user")
        print("  python3 main.py --role assistant --min-length 1000")
        print("  python3 main.py --text 'hello' --date-after '2023-01-01' --date-before '2024-01-01'")
        print("\nOptions:")
        print("  --text <query>           Search for text in messages")
        print("  --role <user|assistant>  Filter by role")
        print("  --date-before <date>      Messages before this date")
        print("  --date-after <date>       Messages after this date")
        print("  --min-length <n>         Minimum text length")
        print("  --max-length <n>          Maximum text length")
        print("  --export                  Export results to exports/ folder")
        return
    
    # Parse arguments
    text_query = None
    role = None
    date_before = None
    date_after = None
    min_length = None
    max_length = None
    should_export = False
    
    i = 1
    while i < len(sys.argv):
        arg = sys.argv[i]
        
        if arg == '--text' and i + 1 < len(sys.argv):
            text_query = sys.argv[i + 1]
            i += 2
        elif arg == '--role' and i + 1 < len(sys.argv):
            role = sys.argv[i + 1]
            if role not in ['user', 'assistant']:
                print(f"Error: role must be 'user' or 'assistant', got '{role}'")
                return
            i += 2
        elif arg == '--date-before' and i + 1 < len(sys.argv):
            try:
                date_before = parse_date(sys.argv[i + 1])
            except ValueError as e:
                print(f"Error: {e}")
                return
            i += 2
        elif arg == '--date-after' and i + 1 < len(sys.argv):
            try:
                date_after = parse_date(sys.argv[i + 1])
            except ValueError as e:
                print(f"Error: {e}")
                return
            i += 2
        elif arg == '--min-length' and i + 1 < len(sys.argv):
            try:
                min_length = int(sys.argv[i + 1])
            except ValueError:
                print(f"Error: min-length must be a number")
                return
            i += 2
        elif arg == '--max-length' and i + 1 < len(sys.argv):
            try:
                max_length = int(sys.argv[i + 1])
            except ValueError:
                print(f"Error: max-length must be a number")
                return
            i += 2
        elif arg == '--export':
            should_export = True
            i += 1
        else:
            print(f"Unknown argument: {arg}")
            return
    
    # Perform search
    results = search_messages(
        messages,
        text_query=text_query,
        role=role,
        date_before=date_before,
        date_after=date_after,
        min_length=min_length,
        max_length=max_length,
    )
    
    # Display results
    print(f"\nFound {len(results)} matching messages\n")
    
    if results:
        print("Sample results (first 5):")
        print("=" * 80)
        for i, msg in enumerate(results[:5], 1):
            role_icon = "👤" if msg['role'] == 'user' else "🤖"
            create_time = msg.get('create_time')
            time_str = datetime.fromtimestamp(create_time).strftime('%Y-%m-%d %H:%M:%S') if create_time else 'N/A'
            
            print(f"\n{i}. {role_icon} [{msg['role'].upper()}] - {time_str}")
            print(f"   Conversation: {msg.get('conversation_title', 'Untitled')}")
            text_preview = msg['text'][:200].replace('\n', ' ')
            print(f"   {text_preview}...")
            print(f"   Length: {len(msg['text'])} chars")
        
        if len(results) > 5:
            print(f"\n... and {len(results) - 5} more messages")
    
    # Export if requested
    if should_export:
        output_file = export_results(results)
        print(f"\n✓ Exported {len(results)} results to {output_file}")


if __name__ == '__main__':
    main()

