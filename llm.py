#!/usr/bin/env python3
"""
Generic LLM module for Gemini API with all features
"""
import os
import time
from typing import List, Dict, Optional, Any, Union
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load environment variables
load_dotenv()


class GeminiLLM:
    """
    Comprehensive Gemini API wrapper with all features.
    
    Features:
    - System instructions
    - Historical messages
    - Images/documents
    - Structured outputs
    - Function calling
    - Google search (grounding)
    - Code execution
    
    Incompatibilities:
    1. structured_output ON: code_execution, function_calling don't work
    2. code_execution ON: structured_output, function_calling don't work
    3. function_calling ON: structured_output, code_execution, grounding don't work
    4. grounding ON: function_calling don't work
    """
    
    MODELS = {
        'gemini-flash-latest': 'gemini-2.5-flash',
        'gemini-flash-lite-latest': 'gemini-2.5-flash-lite',
        'gemini-3-pro-preview': 'gemini-3-pro-preview',
        'gemini-3-flash-preview': 'gemini-3-flash-preview',
    }
    
    THINKING_LEVELS = {
        'minimal': 'MINIMAL',
        'low': 'LOW',
        'medium': 'MEDIUM',
        'high': 'HIGH',
    }
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the Gemini client"""
        self.api_key = api_key or os.getenv('GEMINI_KEY')
        if not self.api_key:
            raise ValueError("GEMINI_KEY not found in environment variables")
        self.client = genai.Client(api_key=self.api_key)
    
    def _validate_compatibility(
        self,
        structured_output: bool,
        code_execution: bool,
        function_calling: bool,
        grounding: bool
    ):
        """Validate feature compatibility"""
        errors = []
        
        if structured_output:
            if code_execution:
                errors.append("structured_output and code_execution are incompatible")
            if function_calling:
                errors.append("structured_output and function_calling are incompatible")
        
        if code_execution:
            if structured_output:
                errors.append("code_execution and structured_output are incompatible")
            if function_calling:
                errors.append("code_execution and function_calling are incompatible")
        
        if function_calling:
            if structured_output:
                errors.append("function_calling and structured_output are incompatible")
            if code_execution:
                errors.append("function_calling and code_execution are incompatible")
            if grounding:
                errors.append("function_calling and grounding are incompatible")
        
        if grounding and function_calling:
            errors.append("grounding and function_calling are incompatible")
        
        if errors:
            raise ValueError("Incompatible features: " + "; ".join(errors))
    
    def generate(
        self,
        prompt: str,
        model: str = 'gemini-flash-latest',
        system_instruction: Optional[str] = None,
        history: Optional[List[Dict[str, str]]] = None,
        images: Optional[List[Union[str, Path]]] = None,
        documents: Optional[List[Union[str, Path]]] = None,
        structured_output: Optional[types.Schema] = None,
        function_declarations: Optional[List[types.FunctionDeclaration]] = None,
        enable_grounding: bool = False,
        enable_code_execution: bool = False,
        temperature: Optional[float] = None,
        max_output_tokens: int = 8192,
        top_p: Optional[float] = None,
        thinking_level: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Generate content with Gemini API.
        
        Args:
            prompt: The user prompt
            model: Model name (gemini-flash-latest, gemini-flash-lite-latest, etc.)
            system_instruction: System instruction text
            history: List of previous messages [{'role': 'user'/'model', 'text': '...'}]
            images: List of image file paths
            documents: List of document file paths
            structured_output: Schema for structured JSON output
            function_declarations: List of function declarations for function calling
            enable_grounding: Enable Google Search grounding
            enable_code_execution: Enable code execution
            temperature: Sampling temperature
            max_output_tokens: Maximum output tokens
            top_p: Top-p sampling
            thinking_level: Thinking level (minimal, low, medium, high)
        
        Returns:
            {
                'response': response content or function calls,
                'delays': {'total': float, 'api_call': float},
                'usage': {'input_tokens': int, 'output_tokens': int, 'thinking_tokens': int}
            }
        """
        start_time = time.time()
        
        # Validate compatibility
        self._validate_compatibility(
            structured_output=structured_output is not None,
            code_execution=enable_code_execution,
            function_calling=function_declarations is not None,
            grounding=enable_grounding
        )
        
        # Get model name
        model_name = self.MODELS.get(model, model)
        
        # Build contents
        contents = []
        
        # Add history if provided
        if history:
            for msg in history:
                role = 'model' if msg['role'] == 'assistant' else msg['role']
                parts = [types.Part.from_text(text=msg['text'])]
                contents.append(types.Content(role=role, parts=parts))
        
        # Build current message parts
        current_parts = []
        
        # Add images
        if images:
            for img_path in images:
                with open(img_path, 'rb') as f:
                    img_data = f.read()
                # Detect mime type
                ext = Path(img_path).suffix.lower()
                mime_map = {
                    '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
                    '.png': 'image/png', '.gif': 'image/gif',
                    '.webp': 'image/webp'
                }
                mime_type = mime_map.get(ext, 'image/jpeg')
                current_parts.append(types.Part.from_bytes(data=img_data, mime_type=mime_type))
        
        # Add documents
        if documents:
            for doc_path in documents:
                with open(doc_path, 'rb') as f:
                    doc_data = f.read()
                # Detect mime type
                ext = Path(doc_path).suffix.lower()
                mime_map = {
                    '.pdf': 'application/pdf',
                    '.txt': 'text/plain',
                    '.md': 'text/markdown',
                }
                mime_type = mime_map.get(ext, 'application/pdf')
                current_parts.append(types.Part.from_bytes(data=doc_data, mime_type=mime_type))
        
        # Add text prompt
        current_parts.append(types.Part.from_text(text=prompt))
        
        contents.append(types.Content(role='user', parts=current_parts))
        
        # Build tools
        tools = []
        if enable_grounding:
            tools.append(types.Tool(googleSearch=types.GoogleSearch()))
        if enable_code_execution:
            tools.append(types.Tool(code_execution=types.ToolCodeExecution()))
        if function_declarations:
            tools.append(types.Tool(function_declarations=function_declarations))
        
        # Build config
        config_params = {
            'max_output_tokens': max_output_tokens,
        }
        
        if temperature is not None:
            config_params['temperature'] = temperature
        if top_p is not None:
            config_params['top_p'] = top_p
        if thinking_level:
            level = self.THINKING_LEVELS.get(thinking_level.lower(), thinking_level.upper())
            config_params['thinking_config'] = types.ThinkingConfig(thinking_level=level)
        if system_instruction:
            config_params['system_instruction'] = [types.Part.from_text(text=system_instruction)]
        if tools:
            config_params['tools'] = tools
        if structured_output:
            config_params['response_mime_type'] = 'application/json'
            config_params['response_schema'] = structured_output
        
        generate_content_config = types.GenerateContentConfig(**config_params)
        
        # Make API call
        api_start = time.time()
        response = self.client.models.generate_content(
            model=model_name,
            contents=contents,
            config=generate_content_config,
        )
        api_end = time.time()
        
        # Parse response
        result_data = {
            'response': None,
            'delays': {
                'total': api_end - start_time,
                'api_call': api_end - api_start,
            },
            'usage': {
                'input_tokens': 0,
                'output_tokens': 0,
                'thinking_tokens': 0,
            }
        }
        
        # Extract usage metadata
        if hasattr(response, 'usage_metadata') and response.usage_metadata:
            usage = response.usage_metadata
            result_data['usage']['input_tokens'] = getattr(usage, 'prompt_token_count', 0) or 0
            result_data['usage']['output_tokens'] = getattr(usage, 'candidates_token_count', 0) or 0
            # Thinking tokens might be in cached or total
            total_tokens = getattr(usage, 'total_token_count', 0) or 0
            result_data['usage']['thinking_tokens'] = max(0, total_tokens - result_data['usage']['input_tokens'] - result_data['usage']['output_tokens'])
        
        # Extract response content
        if hasattr(response, 'candidates') and response.candidates:
            candidate = response.candidates[0]
            if hasattr(candidate, 'content') and candidate.content:
                if hasattr(candidate.content, 'parts') and candidate.content.parts:
                    # Check for function calls
                    if function_declarations and hasattr(response, 'function_calls') and response.function_calls:
                        result_data['response'] = {
                            'type': 'function_calls',
                            'function_calls': [
                                {
                                    'name': fc.name,
                                    'args': dict(fc.args) if hasattr(fc, 'args') else {}
                                }
                                for fc in response.function_calls
                            ]
                        }
                    elif enable_code_execution:
                        # Extract text and code execution results
                        parts_data = []
                        for part in candidate.content.parts:
                            if hasattr(part, 'text') and part.text:
                                parts_data.append({'type': 'text', 'content': part.text})
                            if hasattr(part, 'executable_code') and part.executable_code:
                                parts_data.append({'type': 'code', 'content': part.executable_code.code})
                            if hasattr(part, 'code_execution_result') and part.code_execution_result:
                                parts_data.append({'type': 'code_result', 'content': part.code_execution_result.output})
                        result_data['response'] = parts_data
                    else:
                        # Regular text or structured output
                        result_data['response'] = response.text
        
        end_time = time.time()
        result_data['delays']['total'] = end_time - start_time
        
        return result_data
