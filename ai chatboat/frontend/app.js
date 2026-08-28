/**
 * AI Chatbot - Main Frontend Application Logic
 */

document.addEventListener('DOMContentLoaded', () => {
    // Application State
    let state = {
        sessionId: 'session_' + Math.random().toString(36).substring(2, 9),
        provider: localStorage.getItem('ai_provider') || 'gemini',
        apiKey: localStorage.getItem('ai_api_key') || '',
        selectedModel: localStorage.getItem('ai_model') || 'gemini-1.5-flash',
        systemInstruction: 'You are a helpful, intelligent, and friendly AI assistant.',
        attachedImageBase64: null,
        isGenerating: false,
        backendAvailable: true,
        chatHistory: []
    };

    // Personas Presets
    const PERSONAS = {
        default: 'You are a helpful, intelligent, and friendly AI assistant.',
        coder: 'You are an elite Senior Software Engineer. You write clean, production-ready, well-documented code with optimal performance and best practices.',
        writer: 'You are a master Creative Writer and Copywriter. You compose compelling, poetic, and engaging prose.',
        tutor: 'You are a patient Socratic Science & Math Tutor. Guide users step-by-step through questions using clear explanations and encouraging tone.'
    };

    // DOM Elements Cache
    const elements = {
        // Navigation & Sidebar
        sidebar: document.getElementById('sidebar'),
        toggleSidebarBtn: document.getElementById('toggleSidebarBtn'),
        closeSidebarBtn: document.getElementById('closeSidebarBtn'),
        newChatBtn: document.getElementById('newChatBtn'),
        modelSelector: document.getElementById('modelSelector'),
        activeModelLabel: document.getElementById('activeModelLabel'),
        personaSelector: document.getElementById('personaSelector'),
        customSystemPrompt: document.getElementById('customSystemPrompt'),
        chatHistoryList: document.getElementById('chatHistoryList'),
        clearHistoryBtn: document.getElementById('clearHistoryBtn'),
        backendStatus: document.getElementById('backendStatus'),

        // Chat Window
        messagesContainer: document.getElementById('messagesContainer'),
        welcomeHero: document.getElementById('welcomeHero'),
        chatThread: document.getElementById('chatThread'),
        suggestionCards: document.querySelectorAll('.suggestion-card'),

        // Input Dock
        chatInput: document.getElementById('chatInput'),
        sendBtn: document.getElementById('sendBtn'),
        stopBtn: document.getElementById('stopBtn'),
        imageFileInput: document.getElementById('imageFileInput'),
        attachmentPreviewBar: document.getElementById('attachmentPreviewBar'),
        previewImage: document.getElementById('previewImage'),
        removeAttachmentBtn: document.getElementById('removeAttachmentBtn'),

        // Settings Modal
        settingsModal: document.getElementById('settingsModal'),
        openSettingsBtn: document.getElementById('openSettingsBtn'),
        quickSettingsBtn: document.getElementById('quickSettingsBtn'),
        themeToggleBtn: document.getElementById('themeToggleBtn'),
        closeSettingsModalBtn: document.getElementById('closeSettingsModalBtn'),
        cancelSettingsBtn: document.getElementById('cancelSettingsBtn'),
        saveApiKeyBtn: document.getElementById('saveApiKeyBtn'),
        providerInput: document.getElementById('providerInput'),
        apiKeyInput: document.getElementById('apiKeyInput'),
        toggleApiKeyVisBtn: document.getElementById('toggleApiKeyVisBtn')
    };

    // Initialize App
    init();

    function init() {
        // Configure Marked Renderer for Markdown
        if (typeof marked !== 'undefined') {
            marked.setOptions({
                highlight: function (code, lang) {
                    if (typeof hljs !== 'undefined') {
                        const language = hljs.getLanguage(lang) ? lang : 'plaintext';
                        return hljs.highlight(code, { language }).value;
                    }
                    return code;
                },
                breaks: true
            });
        }

        // Restore saved settings
        if (state.apiKey && elements.apiKeyInput) {
            elements.apiKeyInput.value = state.apiKey;
        }
        if (state.provider && elements.providerInput) {
            elements.providerInput.value = state.provider;
        }
        if (state.selectedModel && elements.modelSelector) {
            elements.modelSelector.value = state.selectedModel;
            const selectedOption = elements.modelSelector.options[elements.modelSelector.selectedIndex];
            if (selectedOption && elements.activeModelLabel) {
                elements.activeModelLabel.textContent = selectedOption.text.split('(')[0].trim();
            }
        }

        // Check backend server availability
        checkBackendHealth();

        // Setup UI Event Listeners
        setupEventListeners();
    }

    function setupEventListeners() {
        // Sidebar Toggles
        elements.toggleSidebarBtn?.addEventListener('click', () => elements.sidebar.classList.toggle('open'));
        elements.closeSidebarBtn?.addEventListener('click', () => elements.sidebar.classList.remove('open'));

        // New Chat & Clear History
        elements.newChatBtn?.addEventListener('click', startNewChat);
        elements.clearHistoryBtn?.addEventListener('click', startNewChat);

        // Model Selector
        elements.modelSelector?.addEventListener('change', (e) => {
            state.selectedModel = e.target.value;
            localStorage.setItem('ai_model', state.selectedModel);
            
            // Auto update provider if needed
            if (state.selectedModel.startsWith('gemini')) {
                state.provider = 'gemini';
                if (elements.providerInput) elements.providerInput.value = 'gemini';
            } else if (state.selectedModel.startsWith('gpt')) {
                state.provider = 'openai';
                if (elements.providerInput) elements.providerInput.value = 'openai';
            } else if (state.selectedModel.startsWith('claude')) {
                state.provider = 'anthropic';
                if (elements.providerInput) elements.providerInput.value = 'anthropic';
            } else if (state.selectedModel.startsWith('llama')) {
                state.provider = 'ollama';
                if (elements.providerInput) elements.providerInput.value = 'ollama';
            }
            localStorage.setItem('ai_provider', state.provider);

            const selectedOption = e.target.options[e.target.selectedIndex].text;
            if (elements.activeModelLabel) {
                elements.activeModelLabel.textContent = selectedOption.split('(')[0].trim();
            }
        });

        // Persona Selector
        elements.personaSelector?.addEventListener('change', (e) => {
            const val = e.target.value;
            if (val === 'custom') {
                elements.customSystemPrompt.classList.remove('hidden');
                state.systemInstruction = elements.customSystemPrompt.value;
            } else {
                elements.customSystemPrompt.classList.add('hidden');
                state.systemInstruction = PERSONAS[val] || PERSONAS.default;
            }
        });

        elements.customSystemPrompt?.addEventListener('input', (e) => {
            state.systemInstruction = e.target.value;
        });

        // Suggestion Cards
        elements.suggestionCards.forEach(card => {
            card.addEventListener('click', () => {
                const promptText = card.getAttribute('data-prompt');
                if (promptText) {
                    elements.chatInput.value = promptText;
                    handleSendMessage();
                }
            });
        });

        // Textarea auto-resize & Enter submit
        elements.chatInput?.addEventListener('input', () => {
            elements.chatInput.style.height = 'auto';
            elements.chatInput.style.height = Math.min(elements.chatInput.scrollHeight, 180) + 'px';
        });

        elements.chatInput?.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSendMessage();
            }
        });

        // Send & Stop Buttons
        elements.sendBtn?.addEventListener('click', handleSendMessage);
        elements.stopBtn?.addEventListener('click', stopGeneration);

        // Image Attachment
        elements.imageFileInput?.addEventListener('change', handleImageUpload);
        elements.removeAttachmentBtn?.addEventListener('click', clearImageAttachment);

        // Modal Controls
        elements.openSettingsBtn?.addEventListener('click', openSettingsModal);
        elements.quickSettingsBtn?.addEventListener('click', openSettingsModal);
        elements.closeSettingsModalBtn?.addEventListener('click', closeSettingsModal);
        elements.cancelSettingsBtn?.addEventListener('click', closeSettingsModal);
        elements.saveApiKeyBtn?.addEventListener('click', saveSettings);

        elements.toggleApiKeyVisBtn?.addEventListener('click', () => {
            const type = elements.apiKeyInput.type === 'password' ? 'text' : 'password';
            elements.apiKeyInput.type = type;
            elements.toggleApiKeyVisBtn.innerHTML = type === 'password' ?
                '<i class="fa-regular fa-eye"></i>' : '<i class="fa-regular fa-eye-slash"></i>';
        });

        // Theme Toggle (Dark / Light)
        elements.themeToggleBtn?.addEventListener('click', () => {
            const isDark = document.body.classList.contains('dark-theme');
            if (isDark) {
                document.body.classList.remove('dark-theme');
                document.body.classList.add('light-theme');
                elements.themeToggleBtn.innerHTML = '<i class="fa-solid fa-sun"></i>';
            } else {
                document.body.classList.remove('light-theme');
                document.body.classList.add('dark-theme');
                elements.themeToggleBtn.innerHTML = '<i class="fa-solid fa-moon"></i>';
            }
        });
    }

    async function checkBackendHealth() {
        try {
            const res = await fetch('/api/health', { method: 'GET' });
            if (res.ok) {
                state.backendAvailable = true;
                updateStatusBadge(true, "Backend Connected");
            } else {
                state.backendAvailable = false;
                updateStatusBadge(false, "Backend Offline");
            }
        } catch (e) {
            state.backendAvailable = false;
            updateStatusBadge(false, "Backend Offline");
        }
    }

    function updateStatusBadge(online, text) {
        const dot = elements.backendStatus?.querySelector('.status-dot');
        const label = elements.backendStatus?.querySelector('.status-text');
        if (dot && label) {
            dot.className = online ? 'status-dot online' : 'status-dot';
            label.textContent = text;
        }
    }

    function openSettingsModal() {
        elements.settingsModal.classList.remove('hidden');
    }

    function closeSettingsModal() {
        elements.settingsModal.classList.add('hidden');
    }

    function saveSettings() {
        const key = elements.apiKeyInput.value.trim();
        const provider = elements.providerInput ? elements.providerInput.value : 'openai';
        state.apiKey = key;
        state.provider = provider;
        localStorage.setItem('ai_api_key', key);
        localStorage.setItem('ai_provider', provider);
        closeSettingsModal();
        appendSystemNotification("Settings saved successfully.");
    }

    function handleImageUpload(e) {
        const file = e.target.files[0];
        if (!file) return;

        const reader = new FileReader();
        reader.onload = (event) => {
            state.attachedImageBase64 = event.target.result;
            elements.previewImage.src = event.target.result;
            elements.attachmentPreviewBar.classList.remove('hidden');
        };
        reader.readAsDataURL(file);
    }

    function clearImageAttachment() {
        state.attachedImageBase64 = null;
        elements.imageFileInput.value = '';
        elements.attachmentPreviewBar.classList.add('hidden');
    }

    function startNewChat() {
        state.sessionId = 'session_' + Math.random().toString(36).substring(2, 9);
        state.chatHistory = [];
        elements.chatThread.innerHTML = '';
        elements.welcomeHero.classList.remove('hidden');
        elements.chatInput.value = '';
        elements.chatInput.style.height = 'auto';
        clearImageAttachment();

        // Acknowledge backend clear endpoint
        if (state.backendAvailable) {
            fetch('/api/chat/clear', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ session_id: state.sessionId })
            }).catch(() => { });
        }
    }

    async function handleSendMessage() {
        const prompt = elements.chatInput.value.trim();
        const hasImage = !!state.attachedImageBase64;

        if ((!prompt && !hasImage) || state.isGenerating) return;

        // Hide welcome hero on first message
        elements.welcomeHero.classList.add('hidden');

        // Render User Message
        appendUserMessage(prompt, state.attachedImageBase64);

        // Store user message in history state
        state.chatHistory.push({ role: 'user', content: prompt });

        // Reset input fields
        elements.chatInput.value = '';
        elements.chatInput.style.height = 'auto';
        clearImageAttachment();

        // UI State: Generating
        setGeneratingState(true);

        // Render Assistant Bubble with typing indicator
        const assistantMsgEl = createAssistantBubble();
        const contentBubble = assistantMsgEl.querySelector('.message-bubble');

        try {
            await fetchBackendChatResponse(prompt, contentBubble);
        } catch (error) {
            contentBubble.innerHTML = `<span style="color: #ef4444;"><i class="fa-solid fa-triangle-exclamation"></i> Error: ${error.message}</span>`;
        } finally {
            setGeneratingState(false);
        }
    }

    function setGeneratingState(isGenerating) {
        state.isGenerating = isGenerating;
        if (isGenerating) {
            elements.sendBtn.classList.add('hidden');
            elements.stopBtn.classList.remove('hidden');
        } else {
            elements.sendBtn.classList.remove('hidden');
            elements.stopBtn.classList.add('hidden');
        }
    }

    function stopGeneration() {
        setGeneratingState(false);
    }

    function appendUserMessage(text, imageBase64) {
        const row = document.createElement('div');
        row.className = 'message-row user';

        let imgHtml = '';
        if (imageBase64) {
            imgHtml = `<img src="${imageBase64}" class="bubble-attached-image" alt="Attached image">`;
        }

        row.innerHTML = `
            <div class="avatar"><i class="fa-solid fa-user"></i></div>
            <div class="message-content-wrapper">
                <div class="message-bubble">
                    ${imgHtml}
                    ${escapeHtml(text)}
                </div>
            </div>
        `;

        elements.chatThread.appendChild(row);
        scrollToBottom();
    }

    function createAssistantBubble() {
        const row = document.createElement('div');
        row.className = 'message-row model';

        row.innerHTML = `
            <div class="avatar"><i class="fa-solid fa-sparkles"></i></div>
            <div class="message-content-wrapper">
                <div class="message-bubble">
                    <div class="typing-indicator">
                        <span></span><span></span><span></span>
                    </div>
                </div>
                <div class="message-actions hidden">
                    <button class="action-icon-btn copy-msg-btn" title="Copy text"><i class="fa-regular fa-copy"></i></button>
                    <button class="action-icon-btn speak-msg-btn" title="Read Aloud"><i class="fa-solid fa-volume-high"></i></button>
                </div>
            </div>
        `;

        elements.chatThread.appendChild(row);
        scrollToBottom();
        return row;
    }

    async function fetchBackendChatResponse(prompt, bubbleEl) {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                message: prompt,
                history: state.chatHistory.slice(0, -1), // send prior history
                model: state.selectedModel,
                provider: state.provider,
                api_key: state.apiKey,
                session_id: state.sessionId,
                system_instruction: state.systemInstruction
            })
        });

        if (!response.ok) {
            const errData = await response.json().catch(() => ({}));
            throw new Error(errData.error || `HTTP ${response.status}`);
        }

        const data = await response.json();
        const replyText = data.reply || (data.error ? `⚠️ ${data.error}` : "No response received.");
        renderFormattedMarkdown(bubbleEl, replyText);

        state.chatHistory.push({ role: 'assistant', content: replyText });
        attachBubbleActionEvents(bubbleEl.closest('.message-row'), replyText);
    }

    function renderFormattedMarkdown(containerEl, text) {
        // Parse markdown text
        const rawHtml = marked.parse(text);
        containerEl.innerHTML = rawHtml;

        // Enhance code blocks with headers and copy buttons
        const codeBlocks = containerEl.querySelectorAll('pre code');
        codeBlocks.forEach((codeEl) => {
            const preEl = codeEl.parentElement;
            if (preEl.parentElement.classList.contains('code-block-wrapper')) return;

            const wrapper = document.createElement('div');
            wrapper.className = 'code-block-wrapper';

            const langClass = Array.from(codeEl.classList).find(c => c.startsWith('language-'));
            const lang = langClass ? langClass.replace('language-', '') : 'code';

            const header = document.createElement('div');
            header.className = 'code-header';
            header.innerHTML = `
                <span>${lang.toUpperCase()}</span>
                <button class="copy-code-btn"><i class="fa-regular fa-copy"></i> Copy</button>
            `;

            header.querySelector('.copy-code-btn').addEventListener('click', () => {
                navigator.clipboard.writeText(codeEl.textContent);
                const btn = header.querySelector('.copy-code-btn');
                btn.innerHTML = '<i class="fa-solid fa-check"></i> Copied!';
                setTimeout(() => {
                    btn.innerHTML = '<i class="fa-regular fa-copy"></i> Copy';
                }, 2000);
            });

            preEl.parentNode.insertBefore(wrapper, preEl);
            wrapper.appendChild(header);
            wrapper.appendChild(preEl);
        });

        scrollToBottom();
    }

    function attachBubbleActionEvents(rowEl, text) {
        const actionsContainer = rowEl.querySelector('.message-actions');
        if (!actionsContainer) return;

        actionsContainer.classList.remove('hidden');

        // Copy message action
        const copyBtn = actionsContainer.querySelector('.copy-msg-btn');
        copyBtn?.addEventListener('click', () => {
            navigator.clipboard.writeText(text);
            copyBtn.innerHTML = '<i class="fa-solid fa-check"></i>';
            setTimeout(() => copyBtn.innerHTML = '<i class="fa-regular fa-copy"></i>', 2000);
        });

        // Speech synthesis read aloud action
        const speakBtn = actionsContainer.querySelector('.speak-msg-btn');
        speakBtn?.addEventListener('click', () => {
            if ('speechSynthesis' in window) {
                window.speechSynthesis.cancel();
                const utterance = new SpeechSynthesisUtterance(text.replace(/```[\s\S]*?```/g, ''));
                window.speechSynthesis.speak(utterance);
            }
        });
    }

    function appendSystemNotification(msg) {
        const note = document.createElement('div');
        note.style.cssText = 'text-align: center; font-size: 0.8rem; color: #64748b; margin: 0.5rem 0;';
        note.innerHTML = `<i class="fa-solid fa-circle-info"></i> ${msg}`;
        elements.chatThread.appendChild(note);
        scrollToBottom();
    }

    function scrollToBottom() {
        elements.messagesContainer.scrollTop = elements.messagesContainer.scrollHeight;
    }

    function escapeHtml(str) {
        return str.replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }
});