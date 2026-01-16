/**
 * DataWedge Profile Chatbot - Frontend JavaScript
 */

// Configuration
const API_BASE_URL = 'http://localhost:5000/api';
const SESSION_ID = 'session_' + Date.now();

// State
let currentConfig = {};
let isConfigReady = false;

// DOM Elements
const chatMessages = document.getElementById('chatMessages');
const messageInput = document.getElementById('messageInput');
const sendBtn = document.getElementById('sendBtn');
const sendBtnText = document.getElementById('sendBtnText');
const sendBtnLoading = document.getElementById('sendBtnLoading');
const resetBtn = document.getElementById('resetBtn');
const examplesBtn = document.getElementById('examplesBtn');
const validateBtn = document.getElementById('validateBtn');
const downloadJsonBtn = document.getElementById('downloadJsonBtn');
const generateBtn = document.getElementById('generateBtn');
const configPreview = document.getElementById('configPreview');
const configStatus = document.getElementById('configStatus');
const statusContent = document.getElementById('statusContent');
const missingParams = document.getElementById('missingParams');
const missingList = document.getElementById('missingList');
const validationResults = document.getElementById('validationResults');
const validationContent = document.getElementById('validationContent');
const generationModal = document.getElementById('generationModal');
const generationResult = document.getElementById('generationResult');
const examplesModal = document.getElementById('examplesModal');
const examplesList = document.getElementById('examplesList');

// Event Listeners
sendBtn.addEventListener('click', sendMessage);
messageInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});
resetBtn.addEventListener('click', resetChat);
examplesBtn.addEventListener('click', showExamples);
validateBtn.addEventListener('click', validateConfiguration);
downloadJsonBtn.addEventListener('click', downloadJsonConfiguration);
generateBtn.addEventListener('click', generateDatabase);

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    checkHealth();
});

// Functions
async function checkHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();
        console.log('Server health:', data);
    } catch (error) {
        console.error('Server is not responding:', error);
        addBotMessage('⚠️ Cannot connect to server. Please make sure the backend is running.');
    }
}

async function sendMessage() {
    const message = messageInput.value.trim();
    if (!message) return;

    // Disable input
    setInputEnabled(false);

    // Add user message to chat
    addUserMessage(message);
    messageInput.value = '';

    try {
        // Send to API
        const response = await fetch(`${API_BASE_URL}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                session_id: SESSION_ID,
                message: message,
                current_config: currentConfig
            })
        });

        const data = await response.json();

        // Update config (handle both formats)
        if (data.config) {
            currentConfig = data.config;
            updateConfigPreview();
        } else if (data.current_config) {
            currentConfig = data.current_config;
            updateConfigPreview();
        }

        // Show bot response (don't show if it's raw JSON)
        if (data.response && typeof data.response === 'string') {
            // Don't display if response starts with JSON markers
            if (!data.response.trim().startsWith('{') && !data.response.trim().startsWith('[')) {
                addBotMessage(data.response);
            } else {
                // If it's JSON, show a friendly message instead
                addBotMessage('Configuration updated successfully! Your profile is being prepared.');
            }
        }

        // Update status based on AI response
        if (data.status === 'complete' || data.ready === true) {
            isConfigReady = true;
            updateGenerateButton();
            
            // Show completion message if not already shown
            if (data.status === 'complete') {
                showCompletionMessage();
            }
        } else if (data.ready !== undefined) {
            isConfigReady = data.ready;
            updateGenerateButton();
        }

        // Show missing parameters
        if (data.missing && data.missing.length > 0) {
            showMissingParameters(data.missing);
        } else {
            missingParams.style.display = 'none';
        }

        // Show questions
        if (data.questions && data.questions.length > 0) {
            data.questions.forEach(q => addBotMessage(q));
        }

    } catch (error) {
        console.error('Error sending message:', error);
        addBotMessage('❌ Sorry, I encountered an error. Please try again.');
    } finally {
        setInputEnabled(true);
        messageInput.focus();
    }
}

function addUserMessage(message) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message user-message';
    messageDiv.innerHTML = `
        <div class="message-content">
            <p>${escapeHtml(message)}</p>
        </div>
        <div class="message-avatar">👤</div>
    `;
    chatMessages.appendChild(messageDiv);
    scrollToBottom();
}

function addBotMessage(message) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message bot-message';
    
    // Parse JSON if present
    let content = message;
    if (typeof message === 'object') {
        content = JSON.stringify(message, null, 2);
    }
    
    messageDiv.innerHTML = `
        <div class="message-avatar">🤖</div>
        <div class="message-content">
            ${formatMessage(content)}
        </div>
    `;
    chatMessages.appendChild(messageDiv);
    scrollToBottom();
}

function formatMessage(message) {
    // Convert markdown-like formatting
    let formatted = message
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\n/g, '<br>');
    
    // Convert lists
    if (formatted.includes('- ')) {
        const lines = formatted.split('<br>');
        let inList = false;
        formatted = lines.map(line => {
            if (line.trim().startsWith('- ')) {
                if (!inList) {
                    inList = true;
                    return '<ul><li>' + line.trim().substring(2) + '</li>';
                }
                return '<li>' + line.trim().substring(2) + '</li>';
            } else if (inList) {
                inList = false;
                return '</ul>' + line;
            }
            return line;
        }).join('<br>');
        if (inList) formatted += '</ul>';
    }
    
    return formatted;
}

function updateConfigPreview() {
    if (Object.keys(currentConfig).length === 0) {
        configPreview.innerHTML = `
            <div class="empty-state">
                <p>🤔 No configuration yet</p>
                <p class="text-muted">Start chatting to build your configuration</p>
            </div>
        `;
        return;
    }

    const configJson = JSON.stringify(currentConfig, null, 2);
    configPreview.innerHTML = `
        <pre><code>${escapeHtml(configJson)}</code></pre>
    `;

    // Update status
    configStatus.style.display = 'block';
    const paramCount = Object.keys(currentConfig).length;
    statusContent.innerHTML = `
        <div class="status-item">
            <span class="status-label">Parameters:</span>
            <span class="status-value">${paramCount}</span>
        </div>
        <div class="status-item">
            <span class="status-label">Ready:</span>
            <span class="status-value ${isConfigReady ? 'status-success' : 'status-warning'}">
                ${isConfigReady ? '✓ Yes' : '⏳ Pending'}
            </span>
        </div>
    `;
}

function showMissingParameters(missing) {
    missingParams.style.display = 'block';
    missingList.innerHTML = missing.map(item => 
        `<li>${escapeHtml(item)}</li>`
    ).join('');
}

function updateGenerateButton() {
    generateBtn.disabled = !isConfigReady;
    downloadJsonBtn.disabled = Object.keys(currentConfig).length === 0;
    
    if (isConfigReady) {
        generateBtn.classList.add('btn-success');
        generateBtn.textContent = '⚡ Generate DB (Ready!)';
    } else {
        generateBtn.classList.remove('btn-success');
        generateBtn.textContent = '⚡ Generate DB';
    }
}

function showCompletionMessage() {
    const completionDiv = document.createElement('div');
    completionDiv.className = 'completion-banner';
    completionDiv.innerHTML = `
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    color: white; padding: 20px; border-radius: 8px; margin: 20px 0; 
                    text-align: center; animation: slideIn 0.5s ease-out;">
            <h3 style="margin: 0 0 10px 0;">✅ Profile Configuration Complete!</h3>
            <p style="margin: 0;">Your DataWedge profile is ready. Choose an option:</p>
            <div style="margin-top: 15px; display: flex; gap: 10px; justify-content: center;">
                <button onclick="document.getElementById('downloadJsonBtn').click()" 
                        style="padding: 10px 20px; background: white; color: #667eea; 
                               border: none; border-radius: 5px; cursor: pointer; font-weight: bold;">
                    📄 Download JSON
                </button>
                <button onclick="document.getElementById('generateBtn').click()" 
                        style="padding: 10px 20px; background: #28a745; color: white; 
                               border: none; border-radius: 5px; cursor: pointer; font-weight: bold;">
                    ⚡ Generate Database
                </button>
            </div>
        </div>
    `;
    
    // Add to chat messages (only once)
    if (!document.querySelector('.completion-banner')) {
        chatMessages.appendChild(completionDiv);
        scrollToBottom();
    }
}

async function downloadJsonConfiguration() {
    if (Object.keys(currentConfig).length === 0) {
        alert('No configuration to download');
        return;
    }

    try {
        addBotMessage('📄 Generating DataWedge JSON configuration...');
        
        const response = await fetch(`${API_BASE_URL}/generate-json`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                config: currentConfig,
                save_file: true
            })
        });

        const data = await response.json();

        if (data.success) {
            // Show success message
            addBotMessage(`✅ JSON configuration generated successfully!`);
            
            // Create download link
            const downloadUrl = `${API_BASE_URL.replace('/api', '')}${data.download_url}`;
            
            // Trigger download
            const a = document.createElement('a');
            a.href = downloadUrl;
            a.download = data.download_url.split('/').pop();
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            
            addBotMessage(`📥 Download started: ${a.download}`);
            
            // Show JSON structure preview
            const jsonPreview = JSON.stringify(data.json_structure, null, 2);
            const previewMsg = `
                <div class="json-preview">
                    <h4>📋 Generated DataWedge SET_CONFIG JSON:</h4>
                    <pre><code>${escapeHtml(jsonPreview)}</code></pre>
                    <p class="text-muted">This JSON can be used with DataWedge SET_CONFIG API</p>
                </div>
            `;
            addBotMessage(previewMsg);
            
        } else {
            addBotMessage(`❌ Error generating JSON: ${data.error || 'Unknown error'}`);
            if (data.errors && data.errors.length > 0) {
                addBotMessage('Validation errors:<br>' + data.errors.join('<br>'));
            }
        }

    } catch (error) {
        console.error('Error generating JSON:', error);
        addBotMessage('❌ Failed to generate JSON configuration. Please try again.');
    }
}

async function validateConfiguration() {
    if (Object.keys(currentConfig).length === 0) {
        alert('No configuration to validate');
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/validate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                config: currentConfig
            })
        });

        const data = await response.json();

        // Show validation results
        validationResults.style.display = 'block';
        
        let html = '';
        if (data.valid) {
            html += '<div class="alert alert-success">✓ Configuration is valid!</div>';
        } else {
            html += '<div class="alert alert-error">❌ Configuration has errors</div>';
        }

        if (data.errors && data.errors.length > 0) {
            html += '<h4>Errors:</h4><ul>';
            data.errors.forEach(error => {
                html += `<li class="text-error">${escapeHtml(error)}</li>`;
            });
            html += '</ul>';
        }

        if (data.warnings && data.warnings.length > 0) {
            html += '<h4>Warnings:</h4><ul>';
            data.warnings.forEach(warning => {
                html += `<li class="text-warning">${escapeHtml(warning)}</li>`;
            });
            html += '</ul>';
        }

        validationContent.innerHTML = html;

    } catch (error) {
        console.error('Validation error:', error);
        alert('Error validating configuration');
    }
}

async function generateDatabase() {
    if (!isConfigReady) {
        alert('Configuration is not ready yet. Please complete all required information.');
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/generate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                config: currentConfig
            })
        });

        const data = await response.json();

        if (data.success) {
            showGenerationResult(data);
        } else {
            alert('Error generating database: ' + (data.error || 'Unknown error'));
        }

    } catch (error) {
        console.error('Generation error:', error);
        alert('Error generating database');
    }
}

function showGenerationResult(data) {
    const summary = data.summary || {};
    const tables = summary.tables_populated || {};
    
    generationResult.innerHTML = `
        <div class="success-message">
            <h3>✅ Database Generated Successfully!</h3>
            <p>Your inputs have been inserted into the DataWedge database tables.</p>
        </div>
        <div class="result-details">
            <div class="detail-row">
                <span class="detail-label">Profile Name:</span>
                <span class="detail-value"><strong>${escapeHtml(data.profile_name)}</strong></span>
            </div>
            <div class="detail-row">
                <span class="detail-label">Database File:</span>
                <span class="detail-value">${escapeHtml(data.db_path.split('\\').pop())}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">File Size:</span>
                <span class="detail-value">${formatBytes(summary.db_size)}</span>
            </div>
        </div>
        <div style="background: #f8f9fa; padding: 15px; border-radius: 8px; margin: 15px 0;">
            <h4 style="margin: 0 0 10px 0; color: #667eea;">📊 Data Inserted:</h4>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; font-size: 0.9rem;">
                <div><strong>Profiles:</strong> ${tables.profiles || 0} record(s)</div>
                <div><strong>App Associations:</strong> ${tables.applist || 0} record(s)</div>
                <div><strong>Scanner Parameters:</strong> ${tables.scanner_parameters || 0} record(s)</div>
                <div><strong>Intent Parameters:</strong> ${tables.intent_parameters || 0} record(s)</div>
            </div>
            <p style="margin: 10px 0 0 0; font-size: 0.85rem; color: #6c757d;">
                ✓ All your inputs stored in correct tables matching dwprofile_DWDemo 2.db structure
            </p>
        </div>
        <div class="download-actions">
            <a href="http://localhost:5000${data.download_url}" class="btn btn-primary" download>
                ⬇️ Download Database File
            </a>
            <a href="${API_BASE_URL}/export-json/${data.download_url.split('/').pop()}" 
               class="btn btn-secondary" download>
                📄 Download as JSON
            </a>
        </div>
    `;
    
    showModal(generationModal);
}

async function showExamples() {
    try {
        const response = await fetch(`${API_BASE_URL}/examples`);
        const examples = await response.json();

        let html = '<div class="examples-grid">';
        for (const [key, example] of Object.entries(examples)) {
            html += `
                <div class="example-card">
                    <h3>${formatExampleName(key)}</h3>
                    <pre><code>${JSON.stringify(example, null, 2)}</code></pre>
                    <button class="btn btn-sm" onclick="loadExample('${key}')">Load This Example</button>
                </div>
            `;
        }
        html += '</div>';

        examplesList.innerHTML = html;
        showModal(examplesModal);

    } catch (error) {
        console.error('Error loading examples:', error);
        alert('Error loading examples');
    }
}

function loadExample(exampleKey) {
    fetch(`${API_BASE_URL}/examples`)
        .then(r => r.json())
        .then(examples => {
            currentConfig = examples[exampleKey];
            updateConfigPreview();
            hideModal(examplesModal);
            addBotMessage(`📋 Loaded example: ${formatExampleName(exampleKey)}`);
        });
}

function resetChat() {
    if (confirm('Are you sure you want to reset the chat and configuration?')) {
        fetch(`${API_BASE_URL}/reset-session/${SESSION_ID}`, { method: 'POST' });
        currentConfig = {};
        isConfigReady = false;
        chatMessages.innerHTML = '';
        updateConfigPreview();
        updateGenerateButton();
        missingParams.style.display = 'none';
        validationResults.style.display = 'none';
        configStatus.style.display = 'none';
        
        addBotMessage('Chat reset. Let\'s start fresh! What would you like to configure?');
    }
}

// Modal functions
function showModal(modal) {
    modal.style.display = 'flex';
}

function hideModal(modal) {
    modal.style.display = 'none';
}

// Close modals on click
document.querySelectorAll('.modal-close').forEach(btn => {
    btn.addEventListener('click', (e) => {
        const modal = e.target.closest('.modal');
        hideModal(modal);
    });
});

window.addEventListener('click', (e) => {
    if (e.target.classList.contains('modal')) {
        hideModal(e.target);
    }
});

// Utility functions
function setInputEnabled(enabled) {
    messageInput.disabled = !enabled;
    sendBtn.disabled = !enabled;
    sendBtnText.style.display = enabled ? 'inline' : 'none';
    sendBtnLoading.style.display = enabled ? 'none' : 'inline';
}

function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatExampleName(key) {
    return key.split('_').map(word => 
        word.charAt(0).toUpperCase() + word.slice(1)
    ).join(' ');
}

function formatBytes(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}
