# Chat Completion Format for Fine-Tuning

## 🎯 Overview

This document defines the **chat completion format** for OpenAI/Azure fine-tuning. In this format, the assistant returns function calls as **JSON strings in the content field**, not using the `tool_calls` structure.

**Last Updated**: November 10, 2024  
**Format Type**: Chat Completion with JSON Function Calls

---

## ✅ Correct Format

### **Template**

```json
{
  "messages": [
    {
      "role": "system",
      "content": "You are a system that converts user utterances into JSON function calls."
    },
    {
      "role": "user",
      "content": "Reject this excuse with a note about preventable delay."
    },
    {
      "role": "assistant",
      "content": "{\"name\": \"submit_excuse_decision\", \"arguments\": {\"record_ids\": [\"current\"], \"excuse\": \"No\", \"comment\": \"Preventable delay\", \"updated_by\": \"Manager\"}}"
    }
  ]
}
```

### **Key Points**

1. **System Prompt**: "You are a system that converts user utterances into JSON function calls."
2. **User Message**: Natural language utterance
3. **Assistant Response**: JSON string with `name` and `arguments`
4. **No tool_calls**: Function call is a JSON string in `content`

---

## 📋 Structure Breakdown

### **1. System Message**

```json
{
  "role": "system",
  "content": "You are a system that converts user utterances into JSON function calls."
}
```

**Purpose**: Instructs the model to convert natural language to JSON function calls

### **2. User Message**

```json
{
  "role": "user",
  "content": "Show me late-in records for Atlanta"
}
```

**Purpose**: Natural language input from the user

### **3. Assistant Message (Function Call)**

```json
{
  "role": "assistant",
  "content": "{\"name\": \"get_late_in_records\", \"arguments\": {\"user_name\": \"Manager\", \"station\": \"ATL\"}}"
}
```

**Purpose**: JSON string containing function name and arguments

**JSON Structure in Content**:
```json
{
  "name": "function_name",
  "arguments": {
    "param1": "value1",
    "param2": "value2"
  }
}
```

---

## 🔄 Format Comparison

### **Chat Completion Format (CURRENT) ✅**

```json
{
  "messages": [
    {"role": "system", "content": "You are a system that converts user utterances into JSON function calls."},
    {"role": "user", "content": "Show me Atlanta records"},
    {"role": "assistant", "content": "{\"name\": \"get_late_in_records\", \"arguments\": {\"station\": \"ATL\"}}"}
  ]
}
```

### **Tool Calls Format (NOT USED) ❌**

```json
{
  "messages": [
    {"role": "system", "content": "..."},
    {"role": "user", "content": "Show me Atlanta records"},
    {
      "role": "assistant",
      "tool_calls": [
        {
          "id": "call_abc123",
          "type": "function",
          "function": {
            "name": "get_late_in_records",
            "arguments": "{\"station\": \"ATL\"}"
          }
        }
      ]
    }
  ]
}
```

**Why Chat Completion Format?**
- Simpler structure
- Works with Azure AI Foundry
- Compatible with more platforms
- Easier to parse and validate

---

## 📝 Examples

### **Example 1: Get Records**

```json
{
  "messages": [
    {
      "role": "system",
      "content": "You are a system that converts user utterances into JSON function calls."
    },
    {
      "role": "user",
      "content": "Show me late-in records for Atlanta"
    },
    {
      "role": "assistant",
      "content": "{\"name\": \"get_late_in_records\", \"arguments\": {\"user_name\": \"Manager\", \"station\": \"ATL\"}}"
    }
  ]
}
```

### **Example 2: Submit Decision**

```json
{
  "messages": [
    {
      "role": "system",
      "content": "You are a system that converts user utterances into JSON function calls."
    },
    {
      "role": "user",
      "content": "Approve this excuse - Medical emergency"
    },
    {
      "role": "assistant",
      "content": "{\"name\": \"submit_excuse_decision\", \"arguments\": {\"record_ids\": [\"current\"], \"excuse\": \"Yes\", \"comment\": \"Medical emergency\", \"updated_by\": \"Manager\"}}"
    }
  ]
}
```

### **Example 3: Filter by Date**

```json
{
  "messages": [
    {
      "role": "system",
      "content": "You are a system that converts user utterances into JSON function calls."
    },
    {
      "role": "user",
      "content": "Show me records from November 1 to November 10"
    },
    {
      "role": "assistant",
      "content": "{\"name\": \"filter_records_by_date\", \"arguments\": {\"start_date\": \"2024-11-01\", \"end_date\": \"2024-11-10\"}}"
    }
  ]
}
```

### **Example 4: Filter by Station**

```json
{
  "messages": [
    {
      "role": "system",
      "content": "You are a system that converts user utterances into JSON function calls."
    },
    {
      "role": "user",
      "content": "I need Atlanta, Houston, and Dallas"
    },
    {
      "role": "assistant",
      "content": "{\"name\": \"filter_records_by_station\", \"arguments\": {\"stations\": [\"ATL\", \"HOU\", \"DFW\"]}}"
    }
  ]
}
```

---

## 🔧 Implementation

### **Python Code to Generate Format**

```python
import json

def create_training_example(user_utterance, function_name, function_args):
    """Create a training example in chat completion format"""
    
    # Create function call JSON
    function_call = {
        "name": function_name,
        "arguments": function_args
    }
    
    # Create training example
    example = {
        "messages": [
            {
                "role": "system",
                "content": "You are a system that converts user utterances into JSON function calls."
            },
            {
                "role": "user",
                "content": user_utterance
            },
            {
                "role": "assistant",
                "content": json.dumps(function_call, ensure_ascii=False)
            }
        ]
    }
    
    return example

# Example usage
example = create_training_example(
    user_utterance="Show me Atlanta records",
    function_name="get_late_in_records",
    function_args={"user_name": "Manager", "station": "ATL"}
)

# Write to JSONL
with open("training_data.jsonl", "w") as f:
    f.write(json.dumps(example, ensure_ascii=False) + "\n")
```

---

## ✅ Validation Checklist

Before uploading, verify:

- [ ] Each line is valid JSON
- [ ] `messages` array exists
- [ ] System prompt is: "You are a system that converts user utterances into JSON function calls."
- [ ] User message has natural language content
- [ ] Assistant message has JSON string in content
- [ ] JSON string contains `name` field
- [ ] JSON string contains `arguments` field
- [ ] No `tool_calls` fields
- [ ] No `function_call` fields
- [ ] Arguments are properly formatted

---

## 🧪 Validation Script

```python
import json

def validate_chat_format(file_path):
    """Validate chat completion format"""
    errors = []
    
    with open(file_path, 'r') as f:
        for line_num, line in enumerate(f, 1):
            try:
                example = json.loads(line)
                
                # Check messages exist
                if "messages" not in example:
                    errors.append(f"Line {line_num}: Missing 'messages'")
                    continue
                
                messages = example["messages"]
                
                # Check system message
                if messages[0].get("role") != "system":
                    errors.append(f"Line {line_num}: First message should be system")
                
                # Check for tool_calls (should not exist)
                for msg in messages:
                    if "tool_calls" in msg:
                        errors.append(f"Line {line_num}: Has tool_calls (should use content)")
                    
                    # Validate assistant messages
                    if msg.get("role") == "assistant":
                        content = msg.get("content", "")
                        if content and "{" in content:
                            try:
                                func_call = json.loads(content)
                                if "name" not in func_call:
                                    errors.append(f"Line {line_num}: Missing 'name' in function call")
                                if "arguments" not in func_call:
                                    errors.append(f"Line {line_num}: Missing 'arguments' in function call")
                            except json.JSONDecodeError:
                                errors.append(f"Line {line_num}: Invalid JSON in assistant content")
            
            except json.JSONDecodeError as e:
                errors.append(f"Line {line_num}: Invalid JSON - {e}")
    
    return errors

# Run validation
errors = validate_chat_format("training_data_secure.jsonl")
if errors:
    print("Validation errors:")
    for error in errors[:10]:
        print(f"  - {error}")
else:
    print("✅ All examples valid!")
```

---

## 📊 Benefits of This Format

### **Advantages**

1. **Simplicity**: Easier to understand and implement
2. **Compatibility**: Works with Azure AI Foundry and OpenAI
3. **Flexibility**: Can mix function calls and text responses
4. **Parsing**: Straightforward JSON parsing
5. **Debugging**: Easy to inspect and validate

### **Use Cases**

- ✅ Azure AI Foundry fine-tuning
- ✅ OpenAI fine-tuning
- ✅ Custom function calling systems
- ✅ Intent classification with parameters
- ✅ Structured output generation

---

## 🔄 Converting Between Formats

### **From Tool Calls to Chat Completion**

```python
def convert_tool_calls_to_chat(example):
    """Convert tool_calls format to chat completion format"""
    messages = []
    
    for msg in example["messages"]:
        if "tool_calls" in msg:
            # Extract function call
            tool_call = msg["tool_calls"][0]
            function_name = tool_call["function"]["name"]
            arguments = json.loads(tool_call["function"]["arguments"])
            
            # Create JSON string
            function_call = {
                "name": function_name,
                "arguments": arguments
            }
            
            messages.append({
                "role": "assistant",
                "content": json.dumps(function_call, ensure_ascii=False)
            })
        else:
            messages.append(msg)
    
    return {"messages": messages}
```

---

## 🎯 Best Practices

### **1. Consistent System Prompt**

Always use the same system prompt:
```
"You are a system that converts user utterances into JSON function calls."
```

### **2. Valid JSON in Content**

Ensure assistant content is valid JSON:
```python
content = json.dumps({"name": "func", "arguments": {...}}, ensure_ascii=False)
```

### **3. Proper Escaping**

Use `json.dumps()` to handle escaping automatically:
```python
# Good
content = json.dumps(function_call)

# Bad
content = '{"name": "func", "arguments": {...}}'  # Manual escaping error-prone
```

### **4. Validate Arguments**

Ensure arguments match function signatures:
```python
def validate_arguments(function_name, arguments):
    # Check required parameters
    # Validate types
    # Check value ranges
    pass
```

---

## 📚 Additional Resources

- **OpenAI Fine-Tuning Guide**: https://platform.openai.com/docs/guides/fine-tuning
- **Azure AI Foundry**: https://ai.azure.com
- **JSON Specification**: https://www.json.org/

---

## ✅ Summary

### **Format Requirements**

1. ✅ System prompt: "You are a system that converts user utterances into JSON function calls."
2. ✅ User message: Natural language
3. ✅ Assistant message: JSON string with `name` and `arguments`
4. ✅ No `tool_calls` structure
5. ✅ Valid JSON in content field

### **Quick Commands**

```bash
# Validate format
python3 validate_chat_format.py

# Convert to chat format
python3 convert_to_chat_format.py

# Generate new data
python3 generate_secure_training_data.py

# Upload for fine-tuning
python3 fine_tune_model.py --full
```

---

**Status**: ✅ **FORMAT DOCUMENTED**  
**Version**: 1.0  
**Last Updated**: November 10, 2024  
**Format**: Chat Completion with JSON Function Calls
