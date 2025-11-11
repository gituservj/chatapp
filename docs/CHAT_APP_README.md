# Chat Application - User Guide

## 🤖 Overview

A unified chat application that works with **both fine-tuned and base OpenAI models**, featuring function calling and Station-Based Access Control (SBAC).

---

## ✨ Features

### Dual Model Support
- ✅ **Base Model** (gpt-4o-mini) - Works out of the box
- ✅ **Fine-tuned Model** - Use your custom trained model
- ✅ **Easy Toggle** - Switch between models during chat

### Security & Access Control
- ✅ **RBAC** - Role-Based Access Control
- ✅ **SBAC** - Station-Based Access Control
- ✅ **Input Validation** - All inputs validated
- ✅ **Function Validation** - Security checks on all function calls

### Function Calling
- ✅ **15 Functions** - Complete late-in management
- ✅ **Automatic Validation** - Security checks before execution
- ✅ **Error Handling** - Clear error messages

---

## 🚀 Quick Start

### 1. Set API Key
```bash
export OPENAI_API_KEY='your-openai-api-key'
```

### 2. Run the Application
```bash
python3 chat_app.py
```

### 3. Follow the Setup Prompts

**Model Configuration:**
```
Do you have a fine-tuned model? (y/n): n
✓ Using model: gpt-4o-mini
```

**User Configuration:**
```
Enter your name: John Smith
Select persona (1-5): 1
✓ Chat Session Started
```

### 4. Start Chatting!
```
John Smith: Show me late-in records for Atlanta

🤖 Assistant: I'll retrieve the late-in records for Atlanta station...
```

---

## 📋 Available Commands

| Command | Description |
|---------|-------------|
| `/help` | Show available commands |
| `/toggle` | Toggle between base and fine-tuned model |
| `/model` | Show current model information |
| `/stations` | Show your assigned stations |
| `/history` | Show conversation history |
| `/clear` | Clear conversation history |
| `/quit` | Exit chat |

---

## 👥 Personas & Access Levels

### AMH User
- **Access**: ALL stations
- **Permissions**: All functions
- **Example**: "Show me late-ins across all stations"

### Operations Manager
- **Access**: ALL stations
- **Permissions**: All functions
- **Example**: "Display records for Houston"

### Station Manager
- **Access**: 1 assigned station
- **Permissions**: Most functions (view, filter, submit decisions)
- **Example**: "Show me Atlanta late-ins" (if assigned to ATL)

### Shift Supervisor
- **Access**: 1-2 assigned stations
- **Permissions**: View, filter, submit decisions
- **Example**: "Get late arrivals for DFW"

### Team Lead
- **Access**: 1 assigned station
- **Permissions**: View and filter only
- **Example**: "Show me my station's records"

---

## 💬 Example Conversations

### Example 1: View Records (AMH User)

```
Manager: Show me all late-in records

🤖 Assistant: I'll retrieve all late-in records for you.

🔧 Function Call: get_late_in_records
   Arguments: {
     "user_name": "Manager",
     "station": "ALL",
     "persona": "AMH User"
   }
   ✓ Function executed successfully

🤖 Assistant: I found 45 late-in records across 3 stations (ATL, LAS, HOU) 
from November 1-10, 2024. Would you like to see the details or filter by 
a specific station?
```

### Example 2: Filter by Station (Station Manager)

```
John Smith: Show me Atlanta records

🤖 Assistant: I'll get the late-in records for Atlanta station.

🔧 Function Call: get_late_in_records
   Arguments: {
     "user_name": "John Smith",
     "station": "ATL",
     "persona": "Station Manager"
   }
   ✓ Function executed successfully

🤖 Assistant: Here are the 15 late-in records for Atlanta station...
```

### Example 3: Access Denied (Station Manager)

```
John Smith: Show me Las Vegas records

🤖 Assistant: I'll retrieve the records for Las Vegas.

🔧 Function Call: get_late_in_records
   Arguments: {
     "user_name": "John Smith",
     "station": "LAS",
     "persona": "Station Manager"
   }
   ❌ Validation Failed: ["Access denied: User 'John Smith' (Station Manager) 
   does not have access to station 'LAS'"]

🤖 Assistant: I'm sorry, but you don't have access to Las Vegas station records. 
You have access to: ATL. Would you like to see records for Atlanta instead?
```

### Example 4: Submit Decision

```
Manager: Approve excuse for record 12345 with comment "Valid traffic delay"

🤖 Assistant: I'll submit the excuse decision for you.

🔧 Function Call: submit_excuse_decision
   Arguments: {
     "record_ids": ["12345"],
     "excuse": "Yes",
     "comment": "Valid traffic delay",
     "updated_by": "Manager"
   }
   ✓ Function executed successfully

🤖 Assistant: Excuse decision 'Yes' has been submitted for record 12345. 
The decision was recorded at 2024-11-10T17:30:00.
```

---

## 🔄 Switching Between Models

### During Setup
```
Do you have a fine-tuned model? (y/n): y
Enter fine-tuned model ID: ft:gpt-4o-mini-2024-07-18:org:name:abc123
✓ Fine-tuned model set: ft:gpt-4o-mini-2024-07-18:org:name:abc123

Use fine-tuned model now? (y/n): y
✓ Using model: ft:gpt-4o-mini-2024-07-18:org:name:abc123
```

### During Chat
```
Manager: /toggle
✓ Switched to Base model: gpt-4o-mini

Manager: /toggle
✓ Switched to Fine-tuned model: ft:gpt-4o-mini-2024-07-18:org:name:abc123

Manager: /model
📊 Model Information:
  Current Model: ft:gpt-4o-mini-2024-07-18:org:name:abc123
  Model Type: Fine-tuned
  Base Model: gpt-4o-mini
  Fine-tuned Model: ft:gpt-4o-mini-2024-07-18:org:name:abc123
```

---

## 🔧 Configuration

### ChatConfig Class

```python
class ChatConfig:
    # Model settings
    base_model = "gpt-4o-mini"
    fine_tuned_model = None  # Set your fine-tuned model ID
    use_fine_tuned = False   # Toggle between models
    
    # Feature flags
    enable_function_calling = True
    enable_sbac = True
    enable_validation = True
    
    # History settings
    max_history = 10  # Keep last 10 messages
```

### Customize System Prompts

**Base Model Prompt:**
```python
base_system_prompt = """You are a helpful assistant for managing 
late-in exceptions at various airport stations..."""
```

**Fine-tuned Model Prompt:**
```python
fine_tuned_system_prompt = """You are a specialized assistant 
for late-in exception management..."""
```

---

## 🛠️ Advanced Usage

### Programmatic Usage

```python
from chat_app import ChatConfig, ChatSession

# Setup configuration
config = ChatConfig()
config.set_fine_tuned_model("ft:gpt-4o-mini-2024-07-18:org:name:id")
config.use_fine_tuned = True

# Create session
session = ChatSession(config, "John Smith", "Station Manager")

# Send messages
response = session.send_message("Show me Atlanta late-ins")
print(response)

# Toggle model
config.toggle_model()

# Continue conversation
response = session.send_message("Filter by date range last 7 days")
print(response)
```

### Custom Function Execution

Replace `_simulate_function_execution` with actual backend calls:

```python
def _simulate_function_execution(self, function_name: str, args: Dict) -> Dict:
    """Execute actual backend functions"""
    
    if function_name == "get_late_in_records":
        # Call your actual API
        response = requests.post(
            "https://your-api.com/late-in-records",
            json=args,
            headers={"Authorization": f"Bearer {token}"}
        )
        return response.json()
    
    # ... other functions
```

---

## 🔐 Security Features

### Input Validation
- All user inputs sanitized
- Station codes validated against whitelist
- Employee IDs validated for format
- Date formats checked

### Function Validation
- RBAC checks before execution
- SBAC checks for station access
- Parameter validation
- Error messages with warnings

### Audit Trail
- All function calls logged
- User actions tracked
- Timestamps recorded
- Security events monitored

---

## 🐛 Troubleshooting

### Issue: API Key Not Set
```
Error: OPENAI_API_KEY environment variable not set
```
**Solution:**
```bash
export OPENAI_API_KEY='your-key'
```

### Issue: Fine-tuned Model Not Found
```
Error: The model 'ft:...' does not exist
```
**Solution:**
- Verify model ID is correct
- Check model is deployed
- Use base model instead: `/toggle`

### Issue: Access Denied
```
Error: Access denied: User 'John Smith' does not have access to station 'LAS'
```
**Solution:**
- Check your assigned stations: `/stations`
- Request access from admin
- Use a station you have access to

### Issue: Function Call Failed
```
Error: Validation Failed: ["Invalid station code: INVALID"]
```
**Solution:**
- Use valid station codes: ATL, LAS, HOU, DFW, ORD, LAX, JFK, MIA, ALL
- Check parameter formats
- Review error message for details

---

## 📊 Comparison: Base vs Fine-tuned

| Feature | Base Model | Fine-tuned Model |
|---------|------------|------------------|
| Setup | No training needed | Requires training |
| Response Quality | Good | Optimized for task |
| Function Calling | Supported | Enhanced accuracy |
| Cost | Standard | Slightly higher |
| Latency | Standard | Similar |
| Domain Knowledge | General | Specialized |

### When to Use Base Model
- ✅ Testing and development
- ✅ No training data available
- ✅ General queries
- ✅ Cost-sensitive applications

### When to Use Fine-tuned Model
- ✅ Production deployment
- ✅ High accuracy required
- ✅ Domain-specific queries
- ✅ Consistent responses needed

---

## 📈 Performance Tips

### 1. Optimize History
```python
config.max_history = 5  # Reduce for faster responses
```

### 2. Disable Features for Testing
```python
config.enable_validation = False  # Skip validation
config.enable_function_calling = False  # Text-only mode
```

### 3. Use Streaming (Future Enhancement)
```python
# Stream responses for better UX
response = client.chat.completions.create(
    model=model,
    messages=messages,
    stream=True
)
```

---

## 🎯 Best Practices

### 1. Clear User Context
Always provide user name and persona for proper access control.

### 2. Validate Inputs
Let the application handle validation - don't bypass security checks.

### 3. Monitor Function Calls
Review function calls in logs to understand model behavior.

### 4. Handle Errors Gracefully
The application provides clear error messages - use them to guide users.

### 5. Keep History Manageable
Clear history periodically to maintain context quality.

---

## 🔄 Integration with Existing Systems

### Database Integration
```python
def _simulate_function_execution(self, function_name: str, args: Dict) -> Dict:
    if function_name == "get_late_in_records":
        # Query your database
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM late_in_exceptions 
            WHERE station = %s
        """, (args.get('station'),))
        records = cursor.fetchall()
        return {"status": "success", "data": records}
```

### API Integration
```python
def _simulate_function_execution(self, function_name: str, args: Dict) -> Dict:
    # Call your REST API
    response = requests.post(
        f"{API_BASE_URL}/{function_name}",
        json=args,
        headers={"Authorization": f"Bearer {API_TOKEN}"}
    )
    return response.json()
```

---

## 📚 Additional Resources

- **SBAC Documentation**: [SBAC_IMPLEMENTATION.md](SBAC_IMPLEMENTATION.md)
- **Security Policy**: [SECURITY_POLICY.md](SECURITY_POLICY.md)
- **API Functions**: [api_functions_secure.py](api_functions_secure.py)
- **Fine-tuning Guide**: [FINE_TUNING_SUMMARY.md](FINE_TUNING_SUMMARY.md)

---

## ✅ Summary

### What You Get

- ✅ **Dual Model Support** - Base and fine-tuned models
- ✅ **Easy Switching** - Toggle between models anytime
- ✅ **Function Calling** - 15 secure functions
- ✅ **SBAC** - Station-based access control
- ✅ **Interactive CLI** - User-friendly interface
- ✅ **Validation** - Comprehensive security checks
- ✅ **Error Handling** - Clear error messages
- ✅ **Extensible** - Easy to customize

### Quick Commands

```bash
# Start chat
python3 chat_app.py

# During chat
/help      # Show commands
/toggle    # Switch models
/model     # Show current model
/stations  # Show your stations
/quit      # Exit
```

---

**Version**: 1.0  
**Last Updated**: November 10, 2024  
**Status**: ✅ Production Ready
