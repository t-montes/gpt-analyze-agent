#!/usr/bin/env python3
"""
Comprehensive test suite for llm.py
Tests all features and their combinations while respecting incompatibilities
"""
import json
import tempfile
from pathlib import Path
from llm import GeminiLLM
from google.genai import types


def print_result(test_name: str, result: dict):
    """Pretty print test results"""
    print(f"\n{'='*80}")
    print(f"TEST: {test_name}")
    print(f"{'='*80}")
    print(f"⏱️  Delays: {result['delays']}")
    print(f"📊 Usage: {result['usage']}")
    print(f"📝 Response Type: {type(result['response'])}")
    if isinstance(result['response'], str):
        print(f"📝 Response: {result['response'][:500]}...")
    elif isinstance(result['response'], list):
        print(f"📝 Response Parts: {len(result['response'])} parts")
        for i, part in enumerate(result['response'][:3]):
            print(f"   Part {i+1} ({part['type']}): {str(part.get('content', ''))[:100]}...")
    elif isinstance(result['response'], dict):
        print(f"📝 Response: {json.dumps(result['response'], indent=2)[:500]}...")
    print(f"{'='*80}\n")


def test_basic_prompt():
    """Test 1: Basic prompt"""
    llm = GeminiLLM()
    result = llm.generate(
        prompt="What is 2+2? Answer in one sentence.",
        model='gemini-flash-latest',
    )
    print_result("Basic Prompt", result)
    assert result['response'], "Response should not be empty"
    assert result['usage']['input_tokens'] > 0, "Should have input tokens"
    assert result['usage']['output_tokens'] > 0, "Should have output tokens"


def test_system_instruction():
    """Test 2: System instruction"""
    llm = GeminiLLM()
    result = llm.generate(
        prompt="What's your favorite color?",
        system_instruction="You are a pirate. Always speak like a pirate.",
        model='gemini-flash-latest',
    )
    print_result("System Instruction (Pirate)", result)
    assert result['response'], "Response should not be empty"


def test_conversation_history():
    """Test 3: Conversation history"""
    llm = GeminiLLM()
    result = llm.generate(
        prompt="What did I just ask about?",
        history=[
            {'role': 'user', 'text': 'My name is Tony'},
            {'role': 'assistant', 'text': 'Nice to meet you, Tony!'},
            {'role': 'user', 'text': 'What is machine learning?'},
            {'role': 'assistant', 'text': 'Machine learning is a subset of AI...'},
        ],
        model='gemini-flash-latest',
    )
    print_result("Conversation History", result)
    assert result['response'], "Response should not be empty"


def test_temperature_and_params():
    """Test 4: Temperature and sampling parameters"""
    llm = GeminiLLM()
    result = llm.generate(
        prompt="Write a creative short sentence about AI.",
        temperature=1.5,
        top_p=0.95,
        max_output_tokens=100,
        model='gemini-flash-latest',
    )
    print_result("Temperature & Parameters", result)
    assert result['response'], "Response should not be empty"


def test_thinking_levels():
    """Test 5: Different thinking levels"""
    llm = GeminiLLM()
    
    for level in ['minimal', 'low', 'medium', 'high']:
        result = llm.generate(
            prompt="What is 15 * 23?",
            thinking_level=level,
            model='gemini-3-flash-preview',
        )
        print_result(f"Thinking Level: {level.upper()}", result)
        assert result['response'], f"Response should not be empty for {level}"


def test_grounding():
    """Test 6: Google Search grounding"""
    llm = GeminiLLM()
    result = llm.generate(
        prompt="What's the latest news about AI in 2026?",
        enable_grounding=True,
        model='gemini-3-flash-preview',
    )
    print_result("Google Search Grounding", result)
    assert result['response'], "Response should not be empty"


def test_code_execution():
    """Test 7: Code execution"""
    llm = GeminiLLM()
    result = llm.generate(
        prompt="Calculate the first 10 Fibonacci numbers using Python code.",
        enable_code_execution=True,
        model='gemini-3-flash-preview',
    )
    print_result("Code Execution", result)
    assert result['response'], "Response should not be empty"
    # Note: API might return text description or actual code execution parts
    print(f"ℹ️  Code execution enabled - response format varies by API behavior")


def test_code_execution_with_grounding():
    """Test 8: Code execution + Grounding (compatible)"""
    llm = GeminiLLM()
    result = llm.generate(
        prompt="Search for the current Bitcoin price and calculate what 5 BTC would be worth in USD using code.",
        enable_code_execution=True,
        enable_grounding=True,
        model='gemini-3-flash-preview',
    )
    print_result("Code Execution + Grounding", result)
    assert result['response'], "Response should not be empty"


def test_structured_output():
    """Test 9: Structured JSON output"""
    llm = GeminiLLM()
    
    schema = types.Schema(
        type=types.Type.OBJECT,
        required=["name", "age", "hobbies"],
        properties={
            "name": types.Schema(type=types.Type.STRING),
            "age": types.Schema(type=types.Type.INTEGER),
            "hobbies": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING)
            ),
            "occupation": types.Schema(type=types.Type.STRING),
        }
    )
    
    result = llm.generate(
        prompt="Create a profile for a fictional person who likes technology.",
        structured_output=schema,
        model='gemini-3-flash-preview',
    )
    print_result("Structured Output", result)
    assert result['response'], "Response should not be empty"
    
    # Parse and validate JSON
    try:
        data = json.loads(result['response'])
        assert 'name' in data, "Should have name field"
        assert 'age' in data, "Should have age field"
        assert 'hobbies' in data, "Should have hobbies field"
        print(f"✅ Validated JSON structure: {json.dumps(data, indent=2)}")
    except json.JSONDecodeError:
        print("⚠️  Response is not valid JSON")


def test_structured_output_with_grounding():
    """Test 10: Structured output + Grounding (compatible)"""
    llm = GeminiLLM()
    
    schema = types.Schema(
        type=types.Type.OBJECT,
        required=["topic", "summary", "key_points"],
        properties={
            "topic": types.Schema(type=types.Type.STRING),
            "summary": types.Schema(type=types.Type.STRING),
            "key_points": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING)
            ),
        }
    )
    
    result = llm.generate(
        prompt="Research and summarize the latest developments in quantum computing.",
        structured_output=schema,
        enable_grounding=True,
        model='gemini-3-flash-preview',
    )
    print_result("Structured Output + Grounding", result)
    assert result['response'], "Response should not be empty"


def test_function_calling():
    """Test 11: Function calling"""
    llm = GeminiLLM()
    
    function_declarations = [
        types.FunctionDeclaration(
            name="get_weather",
            description="Get the current weather for a location",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                required=["location"],
                properties={
                    "location": types.Schema(
                        type=types.Type.STRING,
                        description="City name"
                    ),
                    "unit": types.Schema(
                        type=types.Type.STRING,
                        enum=["celsius", "fahrenheit"],
                        description="Temperature unit"
                    ),
                }
            )
        ),
        types.FunctionDeclaration(
            name="calculate_distance",
            description="Calculate distance between two points",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                required=["point1", "point2"],
                properties={
                    "point1": types.Schema(type=types.Type.STRING),
                    "point2": types.Schema(type=types.Type.STRING),
                }
            )
        ),
    ]
    
    result = llm.generate(
        prompt="What's the weather in Paris and New York? Also calculate the distance between them.",
        function_declarations=function_declarations,
        model='gemini-3-flash-preview',
    )
    print_result("Function Calling", result)
    assert result['response'], "Response should not be empty"
    if isinstance(result['response'], dict) and result['response'].get('type') == 'function_calls':
        print(f"✅ Function calls detected: {len(result['response']['function_calls'])} calls")


def test_model_variants():
    """Test 12: Different model variants"""
    llm = GeminiLLM()
    models = [
        'gemini-flash-latest',
        'gemini-flash-lite-latest',
        'gemini-3-flash-preview',
    ]
    
    for model in models:
        result = llm.generate(
            prompt="Say hello in 3 words.",
            model=model,
        )
        print_result(f"Model: {model}", result)
        assert result['response'], f"Response should not be empty for {model}"


def test_incompatibility_structured_and_code():
    """Test 13: Incompatibility - Structured output + Code execution (should fail)"""
    llm = GeminiLLM()
    schema = types.Schema(type=types.Type.OBJECT, properties={})
    
    try:
        result = llm.generate(
            prompt="Test",
            structured_output=schema,
            enable_code_execution=True,
            model='gemini-3-flash-preview',
        )
        print("❌ FAIL: Should have raised ValueError for incompatible features")
        assert False, "Should have raised ValueError"
    except ValueError as e:
        print(f"✅ PASS: Correctly rejected incompatible features: {e}")


def test_incompatibility_function_and_code():
    """Test 14: Incompatibility - Function calling + Code execution (should fail)"""
    llm = GeminiLLM()
    function_declarations = [
        types.FunctionDeclaration(name="test", description="test", parameters=types.Schema(type=types.Type.OBJECT))
    ]
    
    try:
        result = llm.generate(
            prompt="Test",
            function_declarations=function_declarations,
            enable_code_execution=True,
            model='gemini-3-flash-preview',
        )
        print("❌ FAIL: Should have raised ValueError for incompatible features")
        assert False, "Should have raised ValueError"
    except ValueError as e:
        print(f"✅ PASS: Correctly rejected incompatible features: {e}")


def test_incompatibility_function_and_grounding():
    """Test 15: Incompatibility - Function calling + Grounding (should fail)"""
    llm = GeminiLLM()
    function_declarations = [
        types.FunctionDeclaration(name="test", description="test", parameters=types.Schema(type=types.Type.OBJECT))
    ]
    
    try:
        result = llm.generate(
            prompt="Test",
            function_declarations=function_declarations,
            enable_grounding=True,
            model='gemini-3-flash-preview',
        )
        print("❌ FAIL: Should have raised ValueError for incompatible features")
        assert False, "Should have raised ValueError"
    except ValueError as e:
        print(f"✅ PASS: Correctly rejected incompatible features: {e}")


def test_with_system_and_history_and_params():
    """Test 16: Complex combination - System + History + Temperature + Thinking"""
    llm = GeminiLLM()
    result = llm.generate(
        prompt="Continue the story with a surprising twist.",
        system_instruction="You are a creative storyteller.",
        history=[
            {'role': 'user', 'text': 'Tell me a story about a robot'},
            {'role': 'assistant', 'text': 'Once upon a time, there was a robot named Bob...'},
        ],
        temperature=1.2,
        top_p=0.9,
        thinking_level='medium',
        max_output_tokens=200,
        model='gemini-3-flash-preview',
    )
    print_result("Complex Combination: System + History + Params", result)
    assert result['response'], "Response should not be empty"


def test_image_support():
    """Test 17: Image support"""
    llm = GeminiLLM()
    
    # Create a simple test image (1x1 pixel PNG)
    import base64
    png_data = base64.b64decode(
        'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=='
    )
    
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
        f.write(png_data)
        temp_image = f.name
    
    try:
        result = llm.generate(
            prompt="Describe this image briefly.",
            images=[temp_image],
            model='gemini-flash-latest',
        )
        print_result("Image Support", result)
        assert result['response'], "Response should not be empty"
    finally:
        Path(temp_image).unlink()


def test_document_support():
    """Test 18: Document support"""
    llm = GeminiLLM()
    
    # Create a simple test document
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("This is a test document about artificial intelligence and machine learning.")
        temp_doc = f.name
    
    try:
        result = llm.generate(
            prompt="Summarize this document in one sentence.",
            documents=[temp_doc],
            model='gemini-flash-latest',
        )
        print_result("Document Support", result)
        assert result['response'], "Response should not be empty"
    finally:
        Path(temp_doc).unlink()


def quick_test():
    """Quick test of major features (from quick_test.py)"""
    llm = GeminiLLM()
    
    print("\n" + "="*80)
    print("🧪 QUICK TEST MODE - Testing Major Features")
    print("="*80 + "\n")
    
    # 1. Basic prompt
    print("1️⃣  Basic Prompt...")
    result = llm.generate(prompt="Say 'hello' in 2 words", model='gemini-flash-latest')
    print(f"   ✅ Response: {result['response'][:50]}")
    print(f"   📊 Tokens: {result['usage']}, Time: {result['delays']['total']:.2f}s\n")
    
    # 2. System instruction
    print("2️⃣  System Instruction...")
    result = llm.generate(
        prompt="Introduce yourself",
        system_instruction="You are a robot named Beep-Boop",
        model='gemini-flash-latest'
    )
    print(f"   ✅ Response: {result['response'][:80]}...")
    print(f"   📊 Tokens: {result['usage']}\n")
    
    # 3. Structured output
    print("3️⃣  Structured JSON Output...")
    schema = types.Schema(
        type=types.Type.OBJECT,
        required=["color", "number"],
        properties={
            "color": types.Schema(type=types.Type.STRING),
            "number": types.Schema(type=types.Type.INTEGER),
        }
    )
    result = llm.generate(
        prompt="Pick a random color and number",
        structured_output=schema,
        model='gemini-3-flash-preview'
    )
    data = json.loads(result['response'])
    print(f"   ✅ JSON: {data}")
    print(f"   📊 Tokens: {result['usage']}\n")
    
    # 4. Grounding
    print("4️⃣  Google Search Grounding...")
    result = llm.generate(
        prompt="What's a recent AI development in 2026?",
        enable_grounding=True,
        model='gemini-3-flash-preview'
    )
    print(f"   ✅ Response: {result['response'][:100]}...")
    print(f"   📊 Tokens: {result['usage']}\n")
    
    # 5. Code execution
    print("5️⃣  Code Execution...")
    result = llm.generate(
        prompt="Calculate 123 * 456 using Python",
        enable_code_execution=True,
        model='gemini-3-flash-preview'
    )
    print(f"   ✅ Response type: {type(result['response'])}")
    print(f"   📊 Tokens: {result['usage']}\n")
    
    # 6. Function calling
    print("6️⃣  Function Calling...")
    functions = [
        types.FunctionDeclaration(
            name="add_numbers",
            description="Add two numbers",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                required=["a", "b"],
                properties={
                    "a": types.Schema(type=types.Type.NUMBER),
                    "b": types.Schema(type=types.Type.NUMBER),
                }
            )
        )
    ]
    result = llm.generate(
        prompt="Add 15 and 27",
        function_declarations=functions,
        model='gemini-3-flash-preview'
    )
    print(f"   ✅ Response: {result['response']}")
    print(f"   📊 Tokens: {result['usage']}\n")
    
    # 7. Incompatibility check
    print("7️⃣  Incompatibility Check...")
    try:
        result = llm.generate(
            prompt="Test",
            structured_output=schema,
            enable_code_execution=True,
            model='gemini-3-flash-preview'
        )
        print("   ❌ Should have failed!")
        return False
    except ValueError as e:
        print(f"   ✅ Correctly rejected: {str(e)[:60]}...\n")
    
    print("=" * 80)
    print("✅ ALL QUICK TESTS PASSED - LLM Module is working correctly!")
    print("=" * 80 + "\n")
    return True


def main():
    """Run all tests"""
    import sys
    
    # Check for quick mode
    if len(sys.argv) > 1 and sys.argv[1] in ['--quick', '-q', 'quick']:
        quick_test()
        return
    
    print("\n" + "="*80)
    print("COMPREHENSIVE LLM.PY TEST SUITE")
    print("="*80)
    print("💡 Tip: Use '--quick' or '-q' for a faster 7-test verification\n")
    
    tests = [
        ("Basic Prompt", test_basic_prompt),
        ("System Instruction", test_system_instruction),
        ("Conversation History", test_conversation_history),
        ("Temperature & Parameters", test_temperature_and_params),
        ("Thinking Levels", test_thinking_levels),
        ("Google Search Grounding", test_grounding),
        ("Code Execution", test_code_execution),
        ("Code Execution + Grounding", test_code_execution_with_grounding),
        ("Structured Output", test_structured_output),
        ("Structured Output + Grounding", test_structured_output_with_grounding),
        ("Function Calling", test_function_calling),
        ("Model Variants", test_model_variants),
        ("Incompatibility Check: Structured + Code", test_incompatibility_structured_and_code),
        ("Incompatibility Check: Function + Code", test_incompatibility_function_and_code),
        ("Incompatibility Check: Function + Grounding", test_incompatibility_function_and_grounding),
        ("Complex Combination", test_with_system_and_history_and_params),
        ("Image Support", test_image_support),
        ("Document Support", test_document_support),
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        try:
            print(f"\n🧪 Running: {name}...")
            test_func()
            passed += 1
            print(f"✅ PASSED: {name}")
        except Exception as e:
            failed += 1
            print(f"❌ FAILED: {name}")
            print(f"   Error: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\n{'='*80}")
    print(f"TEST SUMMARY")
    print(f"{'='*80}")
    print(f"✅ Passed: {passed}/{len(tests)}")
    print(f"❌ Failed: {failed}/{len(tests)}")
    print(f"{'='*80}\n")


if __name__ == '__main__':
    main()

