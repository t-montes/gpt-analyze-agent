#!/usr/bin/env python3
"""
Agentic query system for ChatGPT export data
"""
import json
from typing import List, Dict, Any, Set
from datetime import datetime
from llm import GeminiLLM
from google.genai import types
from helpers import search_messages, timestamp_to_datetime


class QueryAgent:
    """Agentic system for complex queries with logging"""
    
    def __init__(self, messages: List[Dict], llm: GeminiLLM):
        self.messages = messages
        self.llm = llm
        self.logs: List[Dict[str, Any]] = []
        self.seen_message_ids: Set[str] = set()
        self.all_results: List[Dict] = []
    
    def log(self, step: str, details: Any, timestamp: str = None):
        """Log an agent step"""
        if timestamp is None:
            timestamp = datetime.now().isoformat()
        
        log_entry = {
            'timestamp': timestamp,
            'step': step,
            'details': details
        }
        self.logs.append(log_entry)
        print(f"   📝 {step}: {str(details)[:100]}...")
    
    def plan_strategy(self, query: str) -> Dict[str, Any]:
        """Agent plans the query strategy"""
        self.log("Planning Strategy", f"Analyzing query: {query}")
        
        schema = types.Schema(
            type=types.Type.OBJECT,
            required=["strategy", "reasoning", "needs_keywords", "searches"],
            properties={
                "strategy": types.Schema(
                    type=types.Type.STRING,
                    enum=["single_search", "multi_search", "keyword_expansion"],
                    description="Strategy to use: single_search for simple queries, multi_search for OR/AND, keyword_expansion for concepts"
                ),
                "reasoning": types.Schema(
                    type=types.Type.STRING,
                    description="Why this strategy was chosen"
                ),
                "needs_keywords": types.Schema(
                    type=types.Type.BOOLEAN,
                    description="Whether to search internet for related keywords first"
                ),
                "searches": types.Schema(
                    type=types.Type.ARRAY,
                    description="List of searches to perform",
                    items=types.Schema(
                        type=types.Type.OBJECT,
                        required=["description", "filters"],
                        properties={
                            "description": types.Schema(type=types.Type.STRING),
                            "filters": types.Schema(
                                type=types.Type.OBJECT,
                                properties={
                                    "text_query": types.Schema(type=types.Type.STRING),
                                    "role": types.Schema(
                                        type=types.Type.STRING,
                                        enum=["user", "assistant", "both"]
                                    ),
                                    "min_length": types.Schema(type=types.Type.INTEGER),
                                    "max_length": types.Schema(type=types.Type.INTEGER),
                                }
                            )
                        }
                    )
                ),
            }
        )
        
        system_instruction = """You are a query planning agent for ChatGPT conversation exports.
Analyze the user's query and plan the search strategy.

Guidelines:
- Use "single_search" for simple, direct queries
- Use "multi_search" for OR/AND logic or multiple criteria
- Use "keyword_expansion" for abstract concepts that need related keywords
- Set needs_keywords=true if you need to search internet for related terms
- Break complex queries into multiple specific searches
- For "personal" topics, plan searches for: family, relationships, emotions, private matters, etc.

Examples:
"find messages about Python" -> single_search
"messages about Python or JavaScript" -> multi_search (2 searches)
"personal topics" -> keyword_expansion with needs_keywords=true
"""
        
        result = self.llm.generate(
            prompt=f"Plan strategy for: {query}",
            structured_output=schema,
            system_instruction=system_instruction,
            model='gemini-3-flash-preview'
        )
        
        plan = json.loads(result['response'])
        self.log("Strategy Decided", {
            'strategy': plan['strategy'],
            'reasoning': plan['reasoning'],
            'needs_keywords': plan['needs_keywords'],
            'num_searches': len(plan['searches'])
        })
        
        return plan
    
    def search_keywords(self, concept: str) -> List[str]:
        """Use Google Search to find related keywords"""
        self.log("Keyword Search", f"Searching internet for keywords related to: {concept}")
        
        result = self.llm.generate(
            prompt=f"What are 10-15 specific keywords and phrases related to '{concept}'? Include synonyms, related terms, and common expressions. Be specific and practical.",
            enable_grounding=True,
            model='gemini-3-flash-preview',
            max_output_tokens=500
        )
        
        # Parse keywords from response
        keywords_text = result['response']
        self.log("Keywords Found", keywords_text[:200])
        
        # Extract keywords using LLM
        schema = types.Schema(
            type=types.Type.OBJECT,
            required=["keywords"],
            properties={
                "keywords": types.Schema(
                    type=types.Type.ARRAY,
                    items=types.Schema(type=types.Type.STRING)
                )
            }
        )
        
        extract_result = self.llm.generate(
            prompt=f"Extract the keywords as a list from this text: {keywords_text}",
            structured_output=schema,
            model='gemini-flash-latest'
        )
        
        keywords = json.loads(extract_result['response'])['keywords']
        self.log("Keywords Extracted", {'count': len(keywords), 'keywords': keywords})
        
        return keywords
    
    def execute_search(self, search_def: Dict, search_num: int) -> List[Dict]:
        """Execute a single search"""
        filters = search_def['filters']
        description = search_def['description']
        
        self.log(f"Search {search_num}", {
            'description': description,
            'filters': filters
        })
        
        # Clean up filters
        def clean(val):
            if val == "null" or val == "both" or not val:
                return None
            return val
        
        results = search_messages(
            self.messages,
            text_query=clean(filters.get('text_query')),
            role=clean(filters.get('role')),
            min_length=filters.get('min_length'),
            max_length=filters.get('max_length'),
        )
        
        # Deduplicate
        new_results = []
        for msg in results:
            msg_id = msg['message_id']
            if msg_id not in self.seen_message_ids:
                self.seen_message_ids.add(msg_id)
                new_results.append(msg)
        
        self.log(f"Search {search_num} Results", {
            'total_found': len(results),
            'new_unique': len(new_results),
            'duplicates_skipped': len(results) - len(new_results)
        })
        
        return new_results
    
    def execute_plan(self, plan: Dict) -> List[Dict]:
        """Execute the planned strategy"""
        self.log("Executing Plan", f"Strategy: {plan['strategy']}")
        
        searches = plan['searches']
        
        # If keyword expansion needed, enhance searches with keywords
        if plan['needs_keywords'] and searches:
            first_search = searches[0]
            concept = first_search['filters'].get('text_query', 'personal topics')
            
            keywords = self.search_keywords(concept)
            
            # Expand searches with keywords
            expanded_searches = []
            for keyword in keywords[:10]:  # Limit to 10 keywords to avoid too many searches
                expanded_searches.append({
                    'description': f"Search for '{keyword}'",
                    'filters': {
                        **first_search['filters'],
                        'text_query': keyword
                    }
                })
            
            searches = expanded_searches
            self.log("Searches Expanded", f"Created {len(searches)} searches from keywords")
        
        # Execute all searches
        for i, search_def in enumerate(searches, 1):
            results = self.execute_search(search_def, i)
            self.all_results.extend(results)
        
        self.log("All Searches Complete", {
            'total_searches': len(searches),
            'total_unique_results': len(self.all_results)
        })
        
        return self.all_results
    
    def analyze_results(self) -> Dict[str, Any]:
        """Analyze the final results"""
        self.log("Analyzing Results", f"Analyzing {len(self.all_results)} messages")
        
        if not self.all_results:
            return {
                'total_results': 0,
                'message': 'No results found'
            }
        
        analysis = {
            'total_results': len(self.all_results),
            'by_role': {
                'user': sum(1 for r in self.all_results if r['role'] == 'user'),
                'assistant': sum(1 for r in self.all_results if r['role'] == 'assistant'),
            },
            'date_range': {
                'earliest': str(min([timestamp_to_datetime(r.get('create_time')) for r in self.all_results if r.get('create_time')], default=None)),
                'latest': str(max([timestamp_to_datetime(r.get('create_time')) for r in self.all_results if r.get('create_time')], default=None)),
            },
            'length_stats': {
                'min': min([len(r['text']) for r in self.all_results], default=0),
                'max': max([len(r['text']) for r in self.all_results], default=0),
                'average': sum([len(r['text']) for r in self.all_results]) // len(self.all_results),
            },
            'conversations': len(set(r['conversation_id'] for r in self.all_results if r.get('conversation_id'))),
        }
        
        self.log("Analysis Complete", analysis)
        
        return analysis
    
    def query(self, user_query: str) -> Dict[str, Any]:
        """Main agent query method"""
        self.log("Agent Started", f"Query: {user_query}")
        
        # Plan strategy
        plan = self.plan_strategy(user_query)
        
        # Execute plan
        results = self.execute_plan(plan)
        
        # Analyze results
        analysis = self.analyze_results()
        
        self.log("Agent Complete", f"Processed {len(self.logs)} steps")
        
        return {
            'results': results,
            'analysis': analysis,
            'plan': plan,
            'logs': self.logs,
            'deduplication': {
                'total_seen': len(self.seen_message_ids),
                'unique_results': len(results)
            }
        }

