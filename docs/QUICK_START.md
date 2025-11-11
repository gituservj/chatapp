# 🚀 Quick Start Guide

## ✅ Your Fine-Tuned Model is Ready!

Everything is pre-configured. Just run and start chatting!

---

## 🎯 Run the Application

```bash
python3 chat_app.py
```

---

## 📋 What You'll Be Asked

### **1. Use Fine-Tuned Model?**
```
Do you want to use the fine-tuned model? (y/n): y
```
- **y** = Use your fine-tuned model (recommended)
- **n** = Use base model

### **2. Enter Your Name**
```
Enter your name: Harish
```

### **3. Select Persona**
```
Available Personas:
  1. Station Manager
  2. Operations Manager
  3. Shift Supervisor
  4. Team Lead
  5. AMH User

Select persona (1-5): 1
```

**That's it!** Start chatting.

---

## 💬 Example Commands

Once the chat starts, try:

### **Get Records**
- `"Show me late-in records for Atlanta"`
- `"Display late arrivals for the past 30 days"`
- `"Give me records from November 1 to November 10"`

### **Submit Decisions**
- `"Approve this excuse - Medical emergency"`
- `"Reject with reason: Pattern of tardiness"`
- `"Deny - Did not notify supervisor"`

### **Filter Records**
- `"Filter by ATL and DFW"`
- `"Show me records for employee 8891234"`
- `"Display late arrivals for ORD"`

### **Get Statistics**
- `"Give me an overview"`
- `"Statistics for DFW station"`
- `"Show me the summary"`

### **Export**
- `"Download as CSV"`
- `"Export to Excel"`

---

## 🔧 Special Commands

While chatting, you can use:

- `/help` - Show available commands
- `/model` - Show current model
- `/stations` - Show your assigned stations
- `/toggle` - Switch between base and fine-tuned model
- `/history` - Show conversation history
- `/clear` - Clear conversation history
- `/quit` - Exit chat

---

## 📊 What Happens

### **1. Your Input**
```
You: Show me late-in records for Atlanta
```

### **2. Model Processes**
```
🔧 Function Call (Fine-Tuned): get_late_in_records
   Arguments: {
     "user_name": "Harish",
     "station": "ATL"
   }
   ✓ Function executed successfully
```

### **3. You Get Results**
```
🤖 Assistant: Found 15 records for ATL.
```

---

## 🛡️ Security Features

### **Station-Based Access Control (SBAC)**

**Station Manager**:
- Can only access assigned stations
- Example: If assigned to ATL, can't access DFW

**AMH User**:
- Can access all stations
- Full system access

**Automatic Validation**:
- All requests are validated
- Access denied if unauthorized
- Parameters checked for security

---

## ⚙️ Configuration

All settings are pre-configured in `chat_app.py`:

```python
# Azure OpenAI
azure_endpoint = "https://vjopenai.cognitiveservices.azure.com/"
api_version = "2025-01-01-preview"

# Models
fine_tuned_model = "1-mini-2025-04-14-myvjtest"  # Your deployment
base_model = "gpt-4o-mini"  # Fallback

# Features
enable_function_calling = True
enable_sbac = True
enable_validation = True
```

---

## 🧪 Test First

Before using the chat app, you can test the connection:

```bash
python3 test_azure_connection.py
```

This verifies:
- ✅ Azure connection works
- ✅ Fine-tuned model is accessible
- ✅ Function calls work correctly

---

## 📚 Documentation

- **This Guide**: `QUICK_START.md`
- **Azure Setup**: `AZURE_SETUP_COMPLETE.md`
- **Format Details**: `CHAT_COMPLETION_FORMAT.md`
- **SBAC Details**: `SBAC_IMPLEMENTATION.md`
- **Security**: `SECURITY_POLICY.md`

---

## ❓ Troubleshooting

### **Issue: Model not found**
- Check Azure Portal for deployment name
- Verify deployment is "Succeeded" status
- Ensure API key is correct

### **Issue: Access denied**
- Check your persona (Station Manager vs AMH User)
- Verify assigned stations
- Make sure you're requesting authorized stations

### **Issue: Function not working**
- Check function name spelling
- Verify parameters are correct
- Review error message for details

---

## ✅ Summary

**To start using your fine-tuned model:**

1. Run: `python3 chat_app.py`
2. Answer: `y` (use fine-tuned model)
3. Enter your name
4. Select persona
5. Start chatting!

**That's it!** Your fine-tuned model will convert your natural language requests into function calls automatically.

---

**Enjoy your AI-powered Late-In Exception Management Assistant!** 🎉
