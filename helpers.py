#!/usr/bin/env python3
"""
Helper functions for reading and searching ChatGPT export data
"""
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Callable


def load_json(filepath: str) -> any:
    """Load a JSON file"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def extract_messages(conversation: Dict) -> List[Dict]:
    """
    Extract all messages from a conversation, flattening the tree structure.
    Returns a list of message dicts with conversation context.
    """
    messages = []
    mapping = conversation.get('mapping', {})
    
    for node_id, node in mapping.items():
        msg = node.get('message')
        if not msg:
            continue
        
        author = msg.get('author', {})
        role = author.get('role', 'unknown')
        
        # Only process user and assistant messages
        if role not in ['user', 'assistant']:
            continue
        
        content = msg.get('content', {})
        parts = content.get('parts', [])
        
        # Extract text from parts
        text = ' '.join(str(p) for p in parts if p and isinstance(p, str))
        
        if not text.strip():
            continue
        
        # Create message record
        message_record = {
            'conversation_id': conversation.get('conversation_id') or conversation.get('id'),
            'conversation_title': conversation.get('title', 'Untitled'),
            'message_id': node_id,
            'role': role,
            'text': text,
            'create_time': msg.get('create_time'),
            'update_time': msg.get('update_time'),
            'conversation_create_time': conversation.get('create_time'),
            'conversation_update_time': conversation.get('update_time'),
        }
        
        messages.append(message_record)
    
    return messages


def load_all_messages(data_dir: str = 'data') -> List[Dict]:
    """
    Load all messages from conversations.json
    Returns a flat list of all messages with conversation context.
    """
    conversations = load_json(f'{data_dir}/conversations.json')
    all_messages = []
    
    for conv in conversations:
        messages = extract_messages(conv)
        all_messages.extend(messages)
    
    return all_messages


def timestamp_to_datetime(ts: Optional[float]) -> Optional[datetime]:
    """Convert timestamp to datetime object"""
    if ts is None:
        return None
    try:
        return datetime.fromtimestamp(ts)
    except (ValueError, TypeError, OSError):
        return None


def search_messages(
    messages: List[Dict],
    text_query: Optional[str] = None,
    role: Optional[str] = None,
    date_before: Optional[datetime] = None,
    date_after: Optional[datetime] = None,
    min_length: Optional[int] = None,
    max_length: Optional[int] = None,
) -> List[Dict]:
    """
    Search messages with various filters.
    
    Args:
        messages: List of message dicts
        text_query: Text to search for (case-insensitive)
        role: 'user' or 'assistant'
        date_before: Only messages created before this date
        date_after: Only messages created after this date
        min_length: Minimum text length
        max_length: Maximum text length
    
    Returns:
        Filtered list of messages
    """
    results = []
    
    for msg in messages:
        # Text search
        if text_query:
            if text_query.lower() not in msg.get('text', '').lower():
                continue
        
        # Role filter
        if role:
            if msg.get('role') != role:
                continue
        
        # Date filters
        msg_time = timestamp_to_datetime(msg.get('create_time'))
        if date_before and msg_time:
            if msg_time >= date_before:
                continue
        if date_after and msg_time:
            if msg_time < date_after:
                continue
        
        # Length filters
        text_length = len(msg.get('text', ''))
        if min_length is not None and text_length < min_length:
            continue
        if max_length is not None and text_length > max_length:
            continue
        
        results.append(msg)
    
    return results


def export_results(results: List[Dict], output_dir: str = 'exports') -> str:
    """
    Export search results to JSON file.
    Returns the path to the exported file.
    """
    Path(output_dir).mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = f'{output_dir}/results_{timestamp}.json'
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    return output_file

