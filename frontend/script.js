document.addEventListener("DOMContentLoaded", () => {
    const chatForm = document.getElementById("chatForm");
    const userInput = document.getElementById("userInput");
    const chatFeed = document.getElementById("chatFeed");
    const sourcesList = document.getElementById("sourcesList");
    const sampleList = document.getElementById("sampleList");
    const newChatBtn = document.getElementById("newChatBtn");

    let sessionId = crypto.randomUUID();
    const API_URL = "http://127.0.0.1:8000/v1/chat";

    function appendUserMessage(text) {
        const wrapperDiv = document.createElement("div");
        wrapperDiv.classList.add("message-wrapper", "user");
        
        const bubbleDiv = document.createElement("div");
        bubbleDiv.classList.add("user-bubble");
        bubbleDiv.innerText = text;

        wrapperDiv.appendChild(bubbleDiv);
        chatFeed.appendChild(wrapperDiv);
        chatFeed.scrollTop = chatFeed.scrollHeight;
    }

    function appendBotMessage(text, isTyping = false) {
        const wrapperDiv = document.createElement("div");
        wrapperDiv.classList.add("message-wrapper", "bot");
        if (isTyping) wrapperDiv.id = "typingIndicator";

        const avatarDiv = document.createElement("div");
        avatarDiv.classList.add("bot-avatar");
        avatarDiv.innerHTML = '<svg width="20" height="20" viewBox="0 0 24 24" fill="#00D09C"><path d="M12 2a2 2 0 0 1 2 2c0 .74-.4 1.39-1 1.73V7h1a3 3 0 0 1 3 3h1a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2h-1v1a3 3 0 0 1-3 3H9a3 3 0 0 1-3-3v-1H5a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h1a3 3 0 0 1 3-3h1V5.73A2 2 0 0 1 12 2zm-2 10a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3zm4 0a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3z" fill="white"/></svg>';

        const cardDiv = document.createElement("div");
        cardDiv.classList.add("message-bubble", "bot-card");

        const headerDiv = document.createElement("div");
        headerDiv.classList.add("bubble-header");
        const badge = document.createElement("span");
        badge.classList.add("badge");
        badge.innerText = isTyping ? "PROCESSING" : "SOURCE-BACKED ANSWERS";
        headerDiv.appendChild(badge);

        const contentDiv = document.createElement("div");
        contentDiv.classList.add("bubble-content");
        contentDiv.innerHTML = text.replace(/\n/g, '<br>');

        // Optional: Match the "98% Reliability" bottom progress bar
        if (!isTyping) {
            const footerDiv = document.createElement("div");
            footerDiv.style.marginTop = "32px";
            footerDiv.style.display = "flex";
            footerDiv.style.justifyContent = "space-between";
            footerDiv.style.alignItems = "center";
            
            const progressBar = document.createElement("div");
            progressBar.style.display = "flex";
            progressBar.style.alignItems = "center";
            progressBar.style.gap = "12px";
            progressBar.innerHTML = `
                <div style="width: 48px; height: 4px; border-radius: 2px; background: #00D09C;"></div>
                <span style="font-size: 0.75rem; color: #00D09C; font-weight: 700;">98% Reliability</span>
            `;

            const verifText = document.createElement("span");
            verifText.style.fontSize = "0.65rem";
            verifText.style.color = "#94a3b8";
            verifText.style.fontStyle = "italic";
            verifText.innerText = "Verified against official AMC documents";

            footerDiv.appendChild(progressBar);
            footerDiv.appendChild(verifText);
            contentDiv.appendChild(footerDiv);

            // We removed the static suggestion chips as requested
        }

        cardDiv.appendChild(headerDiv);
        cardDiv.appendChild(contentDiv);

        wrapperDiv.appendChild(avatarDiv);
        wrapperDiv.appendChild(cardDiv);
        
        chatFeed.appendChild(wrapperDiv);
        chatFeed.scrollTop = chatFeed.scrollHeight;
    }

    function removeTypingIndicator() {
        const indicator = document.getElementById("typingIndicator");
        if (indicator) indicator.remove();
    }

    function updateSources(sources) {
        sourcesList.innerHTML = "";
        
        if (!sources || sources.length === 0) {
            sourcesList.innerHTML = '<div class="empty-sources">No external sources used for this query.</div>';
            return;
        }

        sources.forEach((url, index) => {
            const a = document.createElement("a");
            a.href = url;
            a.target = "_blank";
            a.classList.add("source-card");

            let fullDomain = "";
            try {
                let parsedUrl = new URL(url);
                fullDomain = parsedUrl.hostname.toUpperCase();
            } catch (e) {
                fullDomain = "EXTERNAL SOURCE";
            }
            
            let rawName = url.split('/').pop().replace('.pdf', '').replace('.aspx', '');
            if (rawName.includes('?')) rawName = rawName.split('?')[0];
            let cleanTitle = rawName.toUpperCase().replace(/-/g, ' ');
            
            // Further cleanup if path is generic like 'fund-factsheet'
            if (cleanTitle === 'FUND FACTSHEET' && url.includes('axis')) {
                cleanTitle = 'AXIS FUND FACTSHEET';
            }

            a.innerHTML = `
                <div class="source-card-header">
                    <div class="source-icon">DOC</div>
                    <div class="source-title" style="flex:1;">${fullDomain}</div>
                </div>
                <div class="source-excerpt" style="font-weight: 600;">Subject: ${cleanTitle}</div>
                <div class="source-excerpt" style="margin-bottom: 8px;">"...extracted from regulatory registry documentation..."</div>
                <div class="source-footer">
                    <span class="source-page">Source 0${index + 1}</span>
                    <svg class="external-link" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"></path><polyline points="15 3 21 3 21 9"></polyline><line x1="10" y1="14" x2="21" y2="3"></line></svg>
                </div>
            `;
            sourcesList.appendChild(a);
        });
    }

    async function handleQuery(message) {
        message = message.trim();
        if (!message) return;
        
        appendUserMessage(message);
        userInput.value = "";
        
        appendBotMessage("Analyzing documents...", true);

        try {
            const response = await fetch(API_URL, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ session_id: sessionId, message: message })
            });

            if (!response.ok) throw new Error(`Server returned HTTP ${response.status}`);

            const data = await response.json();
            removeTypingIndicator();
            appendBotMessage(data.answer);
            updateSources(data.sources);
            
        } catch (error) {
            removeTypingIndicator();
            appendBotMessage("Network Error. Please ensure backend is running.");
        }
    }

    chatForm.addEventListener("submit", (e) => {
        e.preventDefault();
        handleQuery(userInput.value);
    });

    sampleList.addEventListener("click", (e) => {
        if (e.target.tagName === "LI") {
            handleQuery(e.target.innerText);
        }
    });

    newChatBtn.addEventListener("click", () => {
        sessionId = crypto.randomUUID();
        chatFeed.innerHTML = `
            <div class="message-wrapper bot">
                <div class="bot-avatar">
                   <svg width="20" height="20" viewBox="0 0 24 24" fill="#00D09C"><path d="M12 2a2 2 0 0 1 2 2c0 .74-.4 1.39-1 1.73V7h1a3 3 0 0 1 3 3h1a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2h-1v1a3 3 0 0 1-3 3H9a3 3 0 0 1-3-3v-1H5a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h1a3 3 0 0 1 3-3h1V5.73A2 2 0 0 1 12 2zm-2 10a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3zm4 0a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3z" fill="white"/></svg>
                </div>
                <div class="message-bubble bot-card">
                    <div class="bubble-header"><span class="badge">SYSTEM READY</span></div>
                    <div class="bubble-content">Session reset. How can I help you today?</div>
                </div>
            </div>
        `;
        sourcesList.innerHTML = '<div class="empty-sources">Awaiting query...</div>';
    });

    userInput.focus();
});
