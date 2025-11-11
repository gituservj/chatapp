# OpenAI Fine-Tuning Format Standards

## 🎯 Overview

This document defines the **correct format** for OpenAI fine-tuning training data. Following these standards ensures your JSONL files will be accepted by OpenAI's fine-tuning API.

**Last Updated**: November 10, 2024  
**OpenAI API Version**: 2024-08-01-preview

---

## ⚠️ CRITICAL: Format Change

### **OLD FORMAT (DEPRECATED) ❌**

```json
{
  "messages": [
    {"role": "system", "content": "You are a helpful assistant..."},
    {"role": "user", "content": "Show me records"},
    {
      "role": "assistant",
      "content": null,
      "function_call": {
        "name": "get_late_in_records",
        "arguments": "{\"user_name\": \"Manager\"}"
      }
    }
  ]
}
```

### **NEW FORMAT (REQUIRED) ✅**

```json
{
  "messages": [
    {"role": "system", "content": "You are a helpful assistant..."},
    {"role": "user", "content": "Show me records"},
    {
      "role": "assistant",
      "tool_calls": [
        {
          "id": "call_abc123def456ghi789",
          "type": "function",
          "function": {
            "name": "get_late_in_records",
            "arguments": "{\"user_name\": \"Manager\"}"
          }
        }
      ]
    }
  ]
}
```

**IMPORTANT**: When using `tool_calls`, do NOT include a `content` field (not even `null`). Omit it entirely.

---

## 📋 Key Differences

| Aspect | Old Format | New Format |
|--------|------------|------------|
| **Field Name** | `function_call` | `tool_calls` |
| **Structure** | Object | Array of objects |
| **ID Required** | No | Yes (`id` field) |
| **Type Field** | No | Yes (`type: "function"`) |
| **Nested Function** | Direct | Under `function` key |

---

## ✅ Correct Format Specification

### **1. Basic Message Structure**

```json
{
  "messages": [
    {
      "role": "system",
      "content": "System prompt here"
    },
    {
      "role": "user",
      "content": "User message here"
    },
    {
      "role": "assistant",
      "content": null,
      "tool_calls": [...]
    }
  ]
}
```

### **2. Tool Call Structure**

```json
{
  "role": "assistant",
  "tool_calls": [  // No content field when using tool_calls
    {
      "id": "call_abc123def456ghi789",  // Required: Unique ID
      "type": "function",                // Required: Must be "function"
      "function": {                      // Required: Function details
        "name": "function_name",         // Required: Function name
        "arguments": "{\"key\": \"value\"}"  // Required: JSON string
      }
    }
  ]
}
```

### **3. Tool Call ID Format**

```python
import uuid

def generate_call_id():
    """Generate a unique call ID for tool calls"""
    return f"call_{uuid.uuid4().hex[:24]}"

# Example output: "call_abc123def456ghi789jkl0"
```

### **4. Multiple Tool Calls**

```json
{
  "role": "assistant",
  "tool_calls": [
    {
      "id": "call_first123",
      "type": "function",
      "function": {
        "name": "get_records",
        "arguments": "{\"station\": \"ATL\"}"
      }
    },
    {
      "id": "call_second456",
      "type": "function",
      "function": {
        "name": "get_summary",
        "arguments": "{\"user_name\": \"Manager\"}"
      }
    }
  ]
}
```

### **5. Tool Response Format**

```json
{
  "role": "tool",
  "tool_call_id": "call_abc123def456ghi789",
  "content": "{\"status\": \"success\", \"data\": [...]}"
}
```

---

## 🔧 Implementation Guide

### **Python Code to Generate Correct Format**

```python
import json
import uuid

def generate_call_id():
    """Generate unique tool call ID"""
    return f"call_{uuid.uuid4().hex[:24]}"

def create_function_call_example(user_message, function_name, function_args):
    """Create a training example with correct format"""
    return {
        "messages": [
            {
                "role": "system",
                "content": "You are a helpful assistant for managing late-in exceptions."
            },
            {
                "role": "user",
                "content": user_message
            },
            {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": generate_call_id(),
                        "type": "function",
                        "function": {
                            "name": function_name,
                            "arguments": json.dumps(function_args)
                        }
                    }
                ]
            }
        ]
    }

# Example usage
example = create_function_call_example(
    user_message="Show me Atlanta records",
    function_name="get_late_in_records",
    function_args={"user_name": "Manager", "station": "ATL"}
)

# Write to JSONL
with open("training_data.jsonl", "w") as f:
    f.write(json.dumps(example) + "\n")
```

---

## 🔄 Converting Old Format to New Format

### **Automated Conversion Script**

Use the provided `convert_to_new_format.py` script:

```bash
python3 convert_to_new_format.py
```

This will:
1. Read old format JSONL files
2. Convert `function_call` → `tool_calls`
3. Add required `id` and `type` fields
4. Validate the output
5. Create new files with `_new.jsonl` suffix

### **Manual Conversion Steps**

1. **Change field name**: `function_call` → `tool_calls`
2. **Wrap in array**: `{...}` → `[{...}]`
3. **Add ID**: Generate unique ID with `call_` prefix
4. **Add type**: Set `"type": "function"`
5. **Nest function**: Move name/arguments under `function` key

---

## ✅ Validation Checklist

Before uploading to OpenAI, verify:

- [ ] Each line is valid JSON
- [ ] `messages` array exists
- [ ] No `function_call` fields (old format)
- [ ] All tool calls have `id` field
- [ ] All tool calls have `type: "function"`
- [ ] All tool calls have `function` object
- [ ] Function `arguments` is a JSON string
- [ ] No `role: "function"` (should be `role: "tool"`)
- [ ] Tool responses have `tool_call_id`
- [ ] **CRITICAL**: No `content` field in messages with `tool_calls` (not even `null`)
- [ ] **CRITICAL**: `content` field completely omitted when using `tool_calls`

---

## 🧪 Testing Your Format

### **Quick Validation**

```python
import json

def validate_example(example):
    """Validate a single training example"""
    errors = []
    
    # Check messages exist
    if "messages" not in example:
        errors.append("Missing 'messages' field")
        return errors
    
    for msg in example["messages"]:
        # Check for old format
        if "function_call" in msg:
            errors.append("Found 'function_call' (old format)")
        
        # Check for old role
        if msg.get("role") == "function":
            errors.append("Found role='function' (should be 'tool')")
        
        # Validate tool_calls
        if "tool_calls" in msg:
            for tc in msg["tool_calls"]:
                if "id" not in tc:
                    errors.append("tool_call missing 'id'")
                if "type" not in tc:
                    errors.append("tool_call missing 'type'")
                if "function" not in tc:
                    errors.append("tool_call missing 'function'")
    
    return errors

# Test your file
with open("training_data.jsonl", "r") as f:
    for line_num, line in enumerate(f, 1):
        example = json.loads(line)
        errors = validate_example(example)
        if errors:
            print(f"Line {line_num}: {errors}")
```

---

## 📊 Common Errors and Fixes

### **Error 1: "contains invalid schema"**

**Cause 1**: Using old `function_call` format  
**Cause 2**: Having `content: null` in messages with `tool_calls`

**Fix**:
```bash
python3 convert_to_new_format.py
python3 fix_content_null.py
```

### **Error 2: "tool_call missing id"**

**Cause**: Missing `id` field in tool_calls

**Fix**:
```python
"tool_calls": [{
    "id": "call_abc123",  # Add this
    "type": "function",
    "function": {...}
}]
```

### **Error 3: "invalid tool_call structure"**

**Cause**: Not wrapping in array

**Fix**:
```python
# Wrong
"tool_calls": {"id": "...", ...}

# Correct
"tool_calls": [{"id": "...", ...}]
```

### **Error 4: "function role deprecated"**

**Cause**: Using `role: "function"` for responses

**Fix**:
```python
# Wrong
{"role": "function", "name": "func", "content": "..."}

# Correct
{"role": "tool", "tool_call_id": "call_123", "content": "..."}
```

---

## 🎯 Best Practices

### **1. Always Generate Unique IDs**

```python
import uuid

def generate_call_id():
    return f"call_{uuid.uuid4().hex[:24]}"
```

### **2. Validate Before Upload**

```bash
python3 validate_security.py
python3 convert_to_new_format.py  # Includes validation
```

### **3. Keep Arguments as JSON Strings**

```python
# Correct
"arguments": "{\"station\": \"ATL\"}"

# Wrong
"arguments": {"station": "ATL"}
```

### **4. Use Consistent System Prompts**

```python
SYSTEM_PROMPT = "You are a helpful assistant for managing late-in exceptions. You help managers review and process employee late arrivals."
```

### **5. Test with Small Batch First**

Upload 10-20 examples first to verify format before uploading full dataset.

---

## 📚 Reference Examples

### **Example 1: Simple Function Call**

```json
{
  "messages": [
    {
      "role": "system",
      "content": "You are a helpful assistant for managing late-in exceptions."
    },
    {
      "role": "user",
      "content": "Show me Atlanta records"
    },
    {
      "role": "assistant",
      "content": null,
      "tool_calls": [
        {
          "id": "call_abc123def456ghi789",
          "type": "function",
          "function": {
            "name": "get_late_in_records",
            "arguments": "{\"user_name\": \"Manager\", \"station\": \"ATL\"}"
          }
        }
      ]
    }
  ]
}
```

### **Example 2: With Function Response**

```json
{
  "messages": [
    {
      "role": "system",
      "content": "You are a helpful assistant for managing late-in exceptions."
    },
    {
      "role": "user",
      "content": "Show me Atlanta records"
    },
    {
      "role": "assistant",
      "content": null,
      "tool_calls": [
        {
          "id": "call_abc123",
          "type": "function",
          "function": {
            "name": "get_late_in_records",
            "arguments": "{\"user_name\": \"Manager\", \"station\": \"ATL\"}"
          }
        }
      ]
    },
    {
      "role": "tool",
      "tool_call_id": "call_abc123",
      "content": "{\"status\": \"success\", \"data\": [...]}"
    },
    {
      "role": "assistant",
      "content": "I found 15 late-in records for Atlanta station..."
    }
  ]
}
```

### **Example 3: Text-Only Response**

```json
{
  "messages": [
    {
      "role": "system",
      "content": "You are a helpful assistant for managing late-in exceptions."
    },
    {
      "role": "user",
      "content": "What can you help me with?"
    },
    {
      "role": "assistant",
      "content": "I can help you manage late-in exceptions by viewing records, filtering by station or employee, submitting excuse decisions, and generating reports."
    }
  ]
}
```

---

## 🔧 Tools and Scripts

### **Available Scripts**

1. **convert_to_new_format.py**
   - Converts old format to new format
   - Validates output
   - Creates backup

2. **validate_security.py**
   - Validates JSONL structure
   - Checks for security issues
   - Verifies format compliance

3. **generate_secure_training_data.py**
   - Generates training data in correct format
   - Uses new tool_calls format
   - Includes security controls

---

## ✅ Summary

### **Key Requirements**

1. ✅ Use `tool_calls` (not `function_call`)
2. ✅ Wrap in array: `[{...}]`
3. ✅ Include unique `id` field
4. ✅ Set `type: "function"`
5. ✅ Nest under `function` key
6. ✅ Use `role: "tool"` for responses
7. ✅ Include `tool_call_id` in responses

### **Quick Commands**

```bash
# Convert old format to new
python3 convert_to_new_format.py

# Validate format
python3 validate_security.py

# Generate new training data
python3 generate_secure_training_data.py

# Upload for fine-tuning
python3 fine_tune_model.py --full
```

---

**Status**: ✅ **FORMAT STANDARDS DOCUMENTED**  
**Version**: 1.0  
**Last Updated**: November 10, 2024  
**Applies To**: All future training data generation
