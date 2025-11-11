# 🌐 Web Chat Interfaces - Setup Guide

## ✅ What's Been Created

### **Backend API**
- `chat_backend.py` - Flask API that handles both fine-tuned and base model requests
  - Connects to Azure OpenAI
  - Connects to PostgreSQL database
  - Executes function calls
  - Returns real data

### **HTML Interfaces**
- `finetuned.html` - Chat interface using fine-tuned model
- `basemodel.html` - Chat interface using base model

### **Required Files** (Create these)
- `chat-styles.css` - Shared styles
- `chat-finetuned.js` - JavaScript for fine-tuned interface
- `chat-base.js` - JavaScript for base model interface

---

## 🚀 Quick Start

### **Step 1: Start the Backend**

```bash
python3 chat_backend.py
```

This starts the Flask API on `http://localhost:5000`

### **Step 2: Open the HTML Files**

**Fine-Tuned Model:**
```bash
open finetuned.html
```

**Base Model:**
```bash
open basemodel.html
```

---

## 📋 Complete File Structure

```
ChatBot/
├── chat_backend.py          ✅ Created - Flask API
├── finetuned.html           ✅ Created - Fine-tuned UI
├── basemodel.html           ✅ Created - Base model UI
├── chat-styles.css          ⚠️  Need to create
├── chat-finetuned.js        ⚠️  Need to create
├── chat-base.js             ⚠️  Need to create
└── WEB_CHAT_README.md       ✅ This file
```

---

## 📝 chat-styles.css (Create this file)

```css
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    height: 100vh;
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 20px;
}

.chat-container {
    width: 100%;
    max-width: 900px;
    height: 90vh;
    background: white;
    border-radius: 20px;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
    display: flex;
    flex-direction: column;
}

.chat-header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 20px 30px;
    display: flex;
    align-items: center;
    gap: 15px;
}

.model-badge {
    background: rgba(255, 255, 255, 0.2);
    padding: 5px 15px;
    border-radius: 20px;
    font-size: 12px;
}

.chat-messages {
    flex: 1;
    overflow-y: auto;
    padding: 30px;
    background: #f8f9fa;
}

.message {
    margin-bottom: 20px;
    display: flex;
    gap: 15px;
}

.message.user {
    flex-direction: row-reverse;
}

.message-avatar {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: bold;
    font-size: 12px;
}

.message.user .message-avatar {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
}

.message.assistant .message-avatar {
    background: #e9ecef;
    color: #495057;
}

.message-content {
    max-width: 70%;
    padding: 15px 20px;
    border-radius: 20px;
}

.message.user .message-content {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
}

.message.assistant .message-content {
    background: white;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.chat-input-container {
    padding: 20px 30px;
    background: white;
    border-top: 1px solid #e9ecef;
}

.chat-input-wrapper {
    display: flex;
    gap: 15px;
}

.chat-input {
    flex: 1;
    padding: 15px 20px;
    border: 2px solid #e9ecef;
    border-radius: 25px;
    font-size: 15px;
    outline: none;
}

.chat-input:focus {
    border-color: #667eea;
}

.send-button {
    width: 50px;
    height: 50px;
    border-radius: 50%;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    cursor: pointer;
}

.send-button:hover {
    transform: scale(1.1);
}

.records-table {
    width: 100%;
    margin-top: 15px;
    border-collapse: collapse;
    font-size: 13px;
}

.records-table th {
    background: #667eea;
    color: white;
    padding: 10px;
    text-align: left;
}

.records-table td {
    padding: 10px;
    border-bottom: 1px solid #e9ecef;
}

.function-call {
    background: #f8f9fa;
    border-left: 4px solid #667eea;
    padding: 15px;
    margin: 10px 0;
    border-radius: 5px;
    font-family: monospace;
    font-size: 13px;
}
```

---

## 📝 chat-finetuned.js (Create this file)

```javascript
const API_URL = 'http://localhost:5000/api/chat';
let conversationHistory = [];

function handleKeyPress(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
}

async function sendMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();
    
    if (!message) return;

    addMessage('user', message);
    input.value = '';

    const sendButton = document.getElementById('sendButton');
    sendButton.disabled = true;

    try {
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                message: message,
                model_type: 'finetuned',
                history: conversationHistory
            })
        });

        const data = await response.json();

        if (data.status === 'success') {
            conversationHistory.push({role: 'user', content: message});
            conversationHistory.push({role: 'assistant', content: data.assistant_message});
            displayResult(data);
        } else {
            addMessage('assistant', `Error: ${data.message}`);
        }
    } catch (error) {
        addMessage('assistant', `Error: ${error.message}`);
    } finally {
        sendButton.disabled = false;
    }
}

function addMessage(role, content) {
    const container = document.getElementById('chatMessages');
    const div = document.createElement('div');
    div.className = `message ${role}`;
    div.innerHTML = `
        <div class="message-avatar">${role === 'user' ? 'You' : 'AI'}</div>
        <div class="message-content">${content}</div>
    `;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
}

function displayResult(data) {
    const container = document.getElementById('chatMessages');
    const div = document.createElement('div');
    div.className = 'message assistant';
    
    let content = '<div class="message-avatar">AI</div><div class="message-content">';
    
    // Show function call
    if (data.assistant_message && data.assistant_message.includes('{')) {
        try {
            const func = JSON.parse(data.assistant_message);
            content += `<div class="function-call">
                <strong>Function:</strong> ${func.name}<br>
                <strong>Arguments:</strong> ${JSON.stringify(func.arguments, null, 2)}
            </div>`;
        } catch (e) {}
    }
    
    // Show results
    if (data.function_result && data.function_result.records) {
        content += `<p>Found ${data.function_result.total_records} records</p>`;
        content += '<table class="records-table"><tr><th>ID</th><th>Employee</th><th>Station</th><th>Late Min</th><th>Status</th></tr>';
        data.function_result.records.slice(0, 10).forEach(r => {
            content += `<tr>
                <td>${r.id}</td>
                <td>${r.emp_name}</td>
                <td>${r.station}</td>
                <td>${r.late_minutes}</td>
                <td>${r.status}</td>
            </tr>`;
        });
        content += '</table>';
    } else if (data.function_result && data.function_result.summary) {
        const s = data.function_result.summary;
        content += `<p><strong>Summary:</strong></p>
            <p>Total: ${s.total_records} | Pending: ${s.pending_count} | 
            Approved: ${s.approved_count} | Denied: ${s.denied_count}</p>`;
    }
    
    content += '</div>';
    div.innerHTML = content;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
}
```

---

## 📝 chat-base.js (Create this file)

```javascript
// Same as chat-finetuned.js but with model_type: 'base'
const API_URL = 'http://localhost:5000/api/chat';
let conversationHistory = [];

function handleKeyPress(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
}

async function sendMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();
    
    if (!message) return;

    addMessage('user', message);
    input.value = '';

    const sendButton = document.getElementById('sendButton');
    sendButton.disabled = true;

    try {
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                message: message,
                model_type: 'base',  // ← Different from fine-tuned
                history: conversationHistory
            })
        });

        const data = await response.json();

        if (data.status === 'success') {
            conversationHistory.push({role: 'user', content: message});
            conversationHistory.push({role: 'assistant', content: data.assistant_message});
            addMessage('assistant', data.assistant_message);
        } else {
            addMessage('assistant', `Error: ${data.message}`);
        }
    } catch (error) {
        addMessage('assistant', `Error: ${error.message}`);
    } finally {
        sendButton.disabled = false;
    }
}

function addMessage(role, content) {
    const container = document.getElementById('chatMessages');
    const div = document.createElement('div');
    div.className = `message ${role}`;
    div.innerHTML = `
        <div class="message-avatar">${role === 'user' ? 'You' : 'AI'}</div>
        <div class="message-content">${content}</div>
    `;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
}
```

---

## 🎯 How It Works

### **Fine-Tuned Model (finetuned.html)**
1. User types: "Show me late-in records for Atlanta"
2. Sends to backend with `model_type: 'finetuned'`
3. Backend calls fine-tuned model
4. Model returns: `{"name": "get_late_in_records", "arguments": {"station": "ATL"}}`
5. Backend executes function against database
6. Returns real data from PostgreSQL
7. UI displays results in table

### **Base Model (basemodel.html)**
1. User types: "Show me late-in records for Atlanta"
2. Sends to backend with `model_type: 'base'`
3. Backend calls base GPT-4o-mini model
4. Model returns natural language response
5. UI displays text response

---

## 🔧 Testing

### **1. Start Backend**
```bash
python3 chat_backend.py
```

### **2. Test API**
```bash
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Show me Atlanta records", "model_type": "finetuned"}'
```

### **3. Open HTML Files**
- Open `finetuned.html` in browser
- Open `basemodel.html` in browser
- Try the same query in both

---

## 📊 Expected Results

### **Fine-Tuned Model**
- Converts utterance to function call
- Executes against database
- Shows real data in table
- Fast and accurate

### **Base Model**
- Responds in natural language
- No function execution
- Conversational style
- May need clarification

---

## ✅ Next Steps

1. Create the 3 missing files (CSS and 2 JS files)
2. Start the backend: `python3 chat_backend.py`
3. Open both HTML files in browser
4. Compare the results!

---

**The fine-tuned model will show structured data from your database, while the base model will provide conversational responses!** 🎉
