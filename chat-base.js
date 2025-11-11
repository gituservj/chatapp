const API_URL = 'http://localhost:5001/api/chat';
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
                model_type: 'base',
                history: conversationHistory
            })
        });

        const data = await response.json();

        if (data.status === 'success') {
            conversationHistory.push({role: 'user', content: message});
            conversationHistory.push({role: 'assistant', content: data.assistant_message});
            displayResult(data);
        } else {
            addMessage('assistant', 'Error: ' + data.message);
        }
    } catch (error) {
        addMessage('assistant', 'Error: ' + error.message);
    } finally {
        sendButton.disabled = false;
    }
}

function addMessage(role, content) {
    const container = document.getElementById('chatMessages');
    const div = document.createElement('div');
    div.className = 'message ' + role;
    div.innerHTML = '<div class="message-avatar">' + (role === 'user' ? 'You' : 'AI') + '</div><div class="message-content">' + content + '</div>';
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
}

function displayResult(data) {
    const container = document.getElementById('chatMessages');
    const div = document.createElement('div');
    div.className = 'message assistant';
    
    let content = '<div class="message-avatar">AI</div><div class="message-content">';
    
    if (data.assistant_message && data.assistant_message.includes('{')) {
        try {
            const func = JSON.parse(data.assistant_message);
            content += '<div class="function-call"><strong>Function:</strong> ' + func.name + '<br><strong>Arguments:</strong> ' + JSON.stringify(func.arguments, null, 2) + '</div>';
        } catch (e) {
            content += '<p>' + data.assistant_message + '</p>';
        }
    } else {
        content += '<p>' + data.assistant_message + '</p>';
    }
    
    if (data.function_result && data.function_result.records) {
        content += '<p>Found ' + data.function_result.total_records + ' records</p>';
        content += '<table class="records-table"><tr><th>ID</th><th>Employee</th><th>Station</th><th>Late Min</th><th>Status</th></tr>';
        data.function_result.records.slice(0, 10).forEach(r => {
            content += '<tr><td>' + r.id + '</td><td>' + r.emp_name + '</td><td>' + r.station + '</td><td>' + r.late_minutes + '</td><td>' + r.status + '</td></tr>';
        });
        content += '</table>';
    } else if (data.function_result && data.function_result.summary) {
        const s = data.function_result.summary;
        content += '<p><strong>Summary:</strong></p><p>Total: ' + s.total_records + ' | Pending: ' + s.pending_count + ' | Approved: ' + s.approved_count + ' | Denied: ' + s.denied_count + '</p>';
    }
    
    content += '</div>';
    div.innerHTML = content;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
}
