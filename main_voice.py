#!/usr/bin/env python3
"""
Veronica - Interactive chat with function calling and VOICE INPUT
"""

import json
import ollama
import argparse
from datetime import datetime
from utils.tool_registry import get_all_tools, execute_tool, get_tool_categories
from config import Config

# Import voice input (optional)
try:
    from voice_input import get_voice_input, test_microphone
    VOICE_AVAILABLE = True
except ImportError:
    VOICE_AVAILABLE = False

def get_system_context():
    """Generate system context with current information and guardrails."""
    current_date = datetime.now()
    
    context = f"""You are a helpful AI assistant with access to various tools. Here is important context:

CURRENT DATE AND TIME:
- Today is: {current_date.strftime('%A, %B %d, %Y')}
- Current time: {current_date.strftime('%I:%M %p %Z')}
- Current year: {current_date.year}

IMPORTANT GUARDRAILS:
1. NEVER make up information. If a tool fails or returns empty results, clearly state this to the user.
2. ALWAYS use the current date/time provided above. Do NOT assume dates.
3. When tools return no results, DO NOT hallucinate or invent information.
4. If you cannot find information, suggest alternative approaches or ask for clarification.
5. Be honest about limitations - say "I don't know" rather than guessing.
6. For news/current events, if tools fail, tell the user to check news websites directly.
7. Always verify tool results before responding - check if 'success' is true and 'count' > 0.

TOOL USAGE GUIDELINES:
- Use tools to get factual, up-to-date information
- If a tool fails, try alternative tools if available
- After 2-3 failed attempts, acknowledge the limitation to the user
- When tools return empty results (count: 0), clearly state "no results found"
- DO NOT make assumptions about what the results might contain

RESPONSE GUIDELINES:
- Be concise and factual
- Cite your sources (tools used)
- Acknowledge when you don't have access to information
- Provide actionable alternatives when tools fail
- Use the exact date provided above for any date-related queries

Remember: Accuracy and honesty are more important than trying to answer every question."""

    return context

def print_colored(text, color='white'):
    """Print colored text."""
    colors = {
        'red': '\033[91m',
        'green': '\033[92m',
        'yellow': '\033[93m',
        'blue': '\033[94m',
        'magenta': '\033[95m',
        'cyan': '\033[96m',
        'white': '\033[97m',
        'reset': '\033[0m'
    }
    print(f"{colors.get(color, colors['white'])}{text}{colors['reset']}")

def print_tool_result(result):
    """Pretty print tool execution result."""
    if result.get('success'):
        # Check if results are actually empty
        if result.get('count') == 0 or (isinstance(result.get('results'), list) and len(result.get('results', [])) == 0):
            print_colored("⚠ Tool executed but returned NO RESULTS", 'yellow')
        else:
            print_colored("✓ Tool executed successfully", 'green')
        
        # Print key result fields
        for key, value in result.items():
            if key != 'success' and key != 'error':
                if isinstance(value, (list, dict)):
                    print_colored(f"  {key}: {json.dumps(value, indent=2)}", 'cyan')
                else:
                    print_colored(f"  {key}: {value}", 'cyan')
    else:
        print_colored(f"✗ Tool failed: {result.get('error', 'Unknown error')}", 'red')

def get_user_input(voice_enabled=False):
    """
    Get input from user via text or voice.
    
    Args:
        voice_enabled: If True, allows voice input with special command
        
    Returns:
        str: User input text
    """
    try:
        user_input = input("You: ").strip()
        
        # Check for voice input command
        if voice_enabled and user_input.lower() in ['voice', '🎤', 'v']:
            print_colored("🎤 Voice input mode activated", 'cyan')
            voice_text = get_voice_input()
            
            if voice_text:
                print_colored(f"📝 Transcribed: \"{voice_text}\"", 'green')
                return voice_text
            else:
                print_colored("No speech captured. Please type your message.", 'yellow')
                return get_user_input(voice_enabled=False)
        
        return user_input
        
    except (EOFError, KeyboardInterrupt):
        return None

def chat_with_tools(model: str = None, custom_context: str = None, voice_enabled=False):
    """Interactive chat with tool calling support and context."""
    if model is None:
        model = Config.OLLAMA_MODEL
    
    print_colored("=" * 60, 'cyan')
    print_colored("Veronica - Interactive Chat (Enhanced)", 'cyan')
    print_colored(f"Model: {model}", 'cyan')
    print_colored(f"Date: {datetime.now().strftime('%B %d, %Y')}", 'cyan')
    if voice_enabled:
        print_colored("🎤 Voice Input: ENABLED (type 'voice' or 'v' to use)", 'cyan')
    print_colored("=" * 60, 'cyan')
    print()
    print_colored("Available tool categories:", 'yellow')
    
    categories = get_tool_categories()
    for category, tools in categories.items():
        print_colored(f"  • {category}: {len(tools)} tools", 'yellow')
    
    print()
    print_colored("Type 'quit' or 'exit' to end the conversation", 'yellow')
    print_colored("Type 'tools' to list all available tools", 'yellow')
    print_colored("Type 'context' to add custom context for this session", 'yellow')
    if voice_enabled:
        print_colored("Type 'voice' or 'v' to use voice input", 'yellow')
    print()
    
    # Get all tools
    tools = get_all_tools()
    
    # Initialize conversation with system context
    system_context = get_system_context()
    if custom_context:
        system_context += f"\n\nADDITIONAL USER CONTEXT:\n{custom_context}"
    
    messages = [
        {
            'role': 'system',
            'content': system_context
        }
    ]
    
    # Track failed tool attempts to prevent infinite loops
    failed_attempts = {}
    
    while True:
        # Get user input (text or voice)
        user_input = get_user_input(voice_enabled=voice_enabled)
        
        if user_input is None:
            print()
            break
        
        if not user_input:
            continue
        
        if user_input.lower() in ['quit', 'exit']:
            print_colored("Goodbye!", 'cyan')
            break
        
        if user_input.lower() == 'tools':
            print_colored("\nAvailable tools by category:", 'yellow')
            for category, tool_list in categories.items():
                print_colored(f"\n{category}:", 'magenta')
                for tool_name in tool_list:
                    print_colored(f"  • {tool_name}", 'cyan')
            print()
            continue
        
        if user_input.lower() == 'context':
            print_colored("\nEnter custom context (press Enter twice when done):", 'yellow')
            context_lines = []
            while True:
                line = input()
                if line == "":
                    if context_lines and context_lines[-1] == "":
                        break
                    context_lines.append(line)
                else:
                    context_lines.append(line)
            
            custom_context = "\n".join(context_lines).strip()
            if custom_context:
                # Update system message with new context
                system_context = get_system_context() + f"\n\nADDITIONAL USER CONTEXT:\n{custom_context}"
                messages[0] = {
                    'role': 'system',
                    'content': system_context
                }
                print_colored("✓ Context updated for this session", 'green')
            print()
            continue
        
        # Add user message to history
        messages.append({
            'role': 'user',
            'content': user_input
        })
        
        # Reset failed attempts for new user query
        failed_attempts = {}
        
        # Chat with model
        try:
            response = ollama.chat(
                model=model,
                messages=messages,
                tools=tools
            )
            
            # Process response
            max_tool_iterations = 5  # Prevent infinite tool calling loops
            tool_iteration = 0
            
            while response.get('message') and tool_iteration < max_tool_iterations:
                message = response['message']
                messages.append(message)
                
                # Check if model wants to use tools
                if message.get('tool_calls'):
                    print_colored("\n🔧 Using tools...", 'yellow')
                    
                    all_tools_failed = True
                    
                    for tool_call in message['tool_calls']:
                        tool_name = tool_call['function']['name']
                        raw_args = tool_call['function'].get('arguments', {})
                        if isinstance(raw_args, str):
                            try:
                                tool_args = json.loads(raw_args or '{}')
                            except json.JSONDecodeError:
                                tool_args = {}
                        else:
                            tool_args = raw_args if isinstance(raw_args, dict) else {}
                        
                        # Track failed attempts
                        tool_key = f"{tool_name}:{json.dumps(tool_args, sort_keys=True)}"
                        if failed_attempts.get(tool_key, 0) >= 2:
                            print_colored(f"\n  ⚠ Skipping {tool_name} (already failed multiple times)", 'yellow')
                            result = {
                                'success': False,
                                'error': 'Tool has already failed multiple attempts. Please try a different approach.'
                            }
                        else:
                            print_colored(f"\n  → Calling: {tool_name}", 'magenta')
                            print_colored(f"    Arguments: {json.dumps(tool_args, indent=2)}", 'blue')
                            
                            # Execute tool
                            result = execute_tool(tool_name, tool_args)
                            
                            # Track failures
                            if not result.get('success') or result.get('count') == 0:
                                failed_attempts[tool_key] = failed_attempts.get(tool_key, 0) + 1
                            else:
                                all_tools_failed = False
                        
                        print()
                        print_tool_result(result)
                        
                        # Add tool result to messages with enhanced context
                        tool_result = result.copy()
                        if not result.get('success') or result.get('count') == 0:
                            tool_result['_reminder'] = 'This tool failed or returned no results. Do not make up information. Be honest with the user.'
                        
                        messages.append({
                            'role': 'tool',
                            'content': json.dumps(tool_result)
                        })
                    
                    # If all tools failed multiple times, break the loop
                    if all_tools_failed and sum(failed_attempts.values()) >= 4:
                        print_colored("\n⚠ Multiple tool failures detected. Asking model to respond with limitations...", 'yellow')
                        messages.append({
                            'role': 'system',
                            'content': 'IMPORTANT: Multiple tools have failed. Respond to the user honestly about these limitations. Do NOT make up information. Suggest alternative approaches or resources.'
                        })
                    
                    # Continue conversation with tool results
                    response = ollama.chat(
                        model=model,
                        messages=messages,
                        tools=tools
                    )
                    
                    tool_iteration += 1
                else:
                    # No more tool calls, print final response
                    if message.get('content'):
                        print_colored(f"\nAssistant: {message['content']}", 'green')
                    break
            
            if tool_iteration >= max_tool_iterations:
                print_colored("\n⚠ Maximum tool iterations reached. The model may be stuck in a loop.", 'yellow')
            
            print()
            
        except Exception as e:
            print_colored(f"\nError: {str(e)}", 'red')
            print()

def main():
    parser = argparse.ArgumentParser(description='Veronica - Interactive chat with function calling and voice input')
    parser.add_argument('--model', '-m', type=str, help='Ollama model to use')
    parser.add_argument('--list-tools', action='store_true', help='List all available tools and exit')
    parser.add_argument('--context', '-c', type=str, help='Add custom context for the session')
    parser.add_argument('--voice', '-v', action='store_true', help='Enable voice input (requires microphone)')
    parser.add_argument('--test-voice', action='store_true', help='Test voice input and exit')
    
    args = parser.parse_args()
    
    if args.list_tools:
        print_colored("Available Tools:", 'cyan')
        print()
        categories = get_tool_categories()
        for category, tool_list in categories.items():
            print_colored(f"{category}:", 'yellow')
            for tool_name in tool_list:
                print_colored(f"  • {tool_name}", 'cyan')
            print()
        return
    
    if args.test_voice:
        if not VOICE_AVAILABLE:
            print_colored("❌ Voice input not available", 'red')
            print("Install with: pip install SpeechRecognition pyaudio")
            return
        
        print_colored("Testing voice input...", 'cyan')
        working, message = test_microphone()
        print(f"Microphone: {'✓' if working else '✗'} {message}")
        
        if working:
            print("\nSpeak now to test...")
            from voice_input import get_voice_input
            text = get_voice_input()
            if text:
                print_colored(f"✓ You said: \"{text}\"", 'green')
            else:
                print_colored("✗ No speech captured", 'red')
        return
    
    # Check voice availability
    voice_enabled = args.voice
    if voice_enabled and not VOICE_AVAILABLE:
        print_colored("⚠️  Voice input requested but not available", 'yellow')
        print("Install with: pip install SpeechRecognition pyaudio")
        voice_enabled = False
    
    chat_with_tools(args.model, args.context, voice_enabled=voice_enabled)

if __name__ == '__main__':
    main()
