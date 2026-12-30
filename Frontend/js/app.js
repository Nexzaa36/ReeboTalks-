
const API_URL = "http://127.0.0.1:8000/api/chat";

// DOM elements
const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const messages = document.getElementById("messages");
const chatContainer = document.getElementById("chatContainer");
const welcomeScreen = document.getElementById("welcomeScreen");
const newChatBtn = document.getElementById("newChatBtn");
const menuBtn = document.getElementById("menuBtn");
const sidebar = document.getElementById("sidebar");


// Send message on button click
sendBtn.addEventListener("click", sendMessage);


// Send message on Enter key
messageInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
});


// Auto resize textarea
messageInput.addEventListener("input", () => {
    messageInput.style.height = "auto";
    messageInput.style.height =
        Math.min(messageInput.scrollHeight, 120) + "px";
});


// Main message function
async function sendMessage(customMessage = null) {

    const userMessage = (
        customMessage ?? messageInput.value
    ).trim();

    if (!userMessage || sendBtn.disabled) return;

    // Hide welcome screen
    welcomeScreen.style.display = "none";

    // Clear input
    messageInput.value = "";
    messageInput.style.height = "auto";

    // Display user message
    addMessage(userMessage, "user");

    // Show loading state
    const loadingElement = showLoading();

    sendBtn.disabled = true;

    try {

        // Send request to FastAPI
        const response = await fetch(API_URL, {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: userMessage
            })
        });

        if (!response.ok) {
            throw new Error(`API request failed: ${response.status}`);
        }

        const data = await response.json();

        loadingElement.remove();

        // Display AI response
        displayAIResponse(data);

    } catch (error) {

        console.error("Chat Error:", error);

        loadingElement.remove();

        addMessage(
            "Sorry, something went wrong while connecting to the analysis service. Please check whether your FastAPI server is running.",
            "ai"
        );

    } finally {

        sendBtn.disabled = false;
        messageInput.focus();

    }
}


// Add message to chat
function addMessage(content, sender) {

    const messageElement = document.createElement("div");

    messageElement.className =
        sender === "user"
            ? "message user-message"
            : "message ai-message";

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = sender === "user" ? "U" : "R";

    const messageContent = document.createElement("div");
    messageContent.className = "message-content";

    const name = document.createElement("div");
    name.className = "message-name";
    name.textContent = sender === "user" ? "You" : "ReeboTalks";

    const text = document.createElement("div");
    text.className = "message-text";
    text.textContent = content;

    messageContent.appendChild(name);
    messageContent.appendChild(text);

    messageElement.appendChild(avatar);
    messageElement.appendChild(messageContent);

    messages.appendChild(messageElement);

    scrollToBottom();

    return messageContent;
}


// Display AI response and chart
function displayAIResponse(data) {

    if (!data.success) {

        addMessage(
            data.message || "I couldn't process that question.",
            "ai"
        );

        return;
    }

    const messageContent = addMessage(
        generateAnswer(data),
        "ai"
    );

    // Render chart if available
    if (data.chart) {

        const chartElement = document.createElement("div");

        chartElement.className = "chart-container";

        chartElement.id = `chart-${Date.now()}-${Math.random()
            .toString(36).slice(2, 8)}`;

        messageContent.appendChild(chartElement);

        Plotly.newPlot(
            chartElement,
            data.chart.data,
            data.chart.layout,
            {
                responsive: true,
                displayModeBar: true
            }
        );
    }

    scrollToBottom();
}


// Generate readable answer from actual analysis results
function generateAnswer(data) {

    const result = data.result;

    switch (data.analysis_type) {

        case "total_transactions":
            return `Your dataset contains ${Number(result).toLocaleString("en-IN")} transactions.`;

        case "total_amount":
            return `The total transaction amount is ${formatCurrency(result)}.`;

        case "success_rate":
            return `The transaction success rate is ${result}%.`;

        case "average_amount":
            return `The average transaction amount is ${formatCurrency(result)}.`;

        case "transactions_by_app": {
            const [app, count] = Object.entries(result)
                .sort((a, b) => b[1] - a[1])[0];

            return `${app} has the highest number of transactions, with ${Number(count).toLocaleString("en-IN")} transactions.`;
        }

        case "transactions_by_state": {
            const [state, count] = Object.entries(result)
                .sort((a, b) => b[1] - a[1])[0];

            return `${state} has the highest transaction count, with ${Number(count).toLocaleString("en-IN")} transactions.`;
        }

        case "amount_by_state": {
            const [state, amount] = Object.entries(result)
                .sort((a, b) => b[1] - a[1])[0];

            return `${state} generated the highest transaction amount, totalling ${formatCurrency(amount)}.`;
        }

        case "transactions_by_category": {
            const [category, count] = Object.entries(result)
                .sort((a, b) => b[1] - a[1])[0];

            return `${category} has the highest transaction volume, with ${Number(count).toLocaleString("en-IN")} transactions.`;
        }

        case "status_distribution": {
            const total = Object.values(result)
                .reduce((sum, value) => sum + value, 0);

            return Object.entries(result)
                .map(([status, count]) => {
                    const percentage = ((count / total) * 100).toFixed(2);
                    return `${status}: ${Number(count).toLocaleString("en-IN")} (${percentage}%)`;
                })
                .join("\n");
        }

        default:
            return "Your analysis has been completed successfully.";
    }
}


// Format INR currency
function formatCurrency(amount) {

    return new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR",
        maximumFractionDigits: 2
    }).format(amount);

}


// Loading indicator
function showLoading() {

    const messageElement = addMessage(
        "Analyzing your transaction data...",
        "ai"
    );

    messageElement.classList.add("loading-message");

    return messageElement.parentElement;
}


// Scroll chat to bottom
function scrollToBottom() {

    chatContainer.scrollTop = chatContainer.scrollHeight;

}


// Suggestion cards
document.querySelectorAll(".suggestion-card").forEach(card => {

    card.addEventListener("click", () => {

        const question = card.querySelector("small").textContent;

        sendMessage(question);

    });

});


// New chat
newChatBtn.addEventListener("click", () => {

    messages.innerHTML = "";

    welcomeScreen.style.display = "block";

    messageInput.value = "";
    messageInput.style.height = "auto";

    sidebar.classList.remove("open");

    messageInput.focus();

});


// Mobile sidebar
menuBtn.addEventListener("click", () => {

    sidebar.classList.toggle("open");

});
