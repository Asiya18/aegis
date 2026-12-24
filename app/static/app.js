const form = document.querySelector("#chat-form");
const input = document.querySelector("#message-input");
const conversation = document.querySelector("#conversation");
const sendButton = document.querySelector("#send-btn");
const suggestions = document.querySelector("#suggestions");
const newChat = document.querySelector("#new-chat");
const conversationKey = "aegis.conversation";
let conversationId = localStorage.getItem(conversationKey);

function addMessage(role, message, state = "") {
  const row = document.createElement("div");
  row.className = `chat-row ${role}`;
  const bubble = document.createElement("div");
  bubble.className = `chat-bubble ${state}`;
  const label = document.createElement("div");
  label.className = "bubble-label";
  label.textContent = role === "user" ? "YOU" : "AEGIS";
  const text = document.createElement("div");
  text.textContent = message;
  bubble.append(label, text);
  row.append(bubble);
  conversation.append(row);
  row.scrollIntoView({ behavior: "smooth", block: "nearest" });
  return { row, bubble, text };
}

async function sendMessage(value) {
  const message = value.trim();
  if (!message || sendButton.disabled) return;
  document.querySelector("#welcome")?.remove();
  suggestions.hidden = true;
  addMessage("user", message);
  input.value = "";
  input.style.height = "auto";
  sendButton.disabled = true;
  newChat.disabled = true;
  sendButton.innerHTML = "WAIT <span>…</span>";
  const pending = addMessage("assistant", "Waiting for the local model…", "pending");

  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, conversation_id: conversationId }),
    });
    const data = await response.json();
    if (!response.ok) {
      const detail = Array.isArray(data.detail)
        ? "Message must be between 1 and 2,000 characters."
        : (data.detail || "The request could not be completed.");
      throw new Error(detail);
    }
    conversationId = data.conversation_id;
    localStorage.setItem(conversationKey, conversationId);
    pending.text.textContent = data.response || "The agent returned an empty response.";
    pending.bubble.classList.remove("pending");
  } catch (error) {
    pending.text.textContent = `${error.message} Check that the API and Ollama are running.`;
    pending.bubble.classList.remove("pending");
    pending.bubble.classList.add("error");
  } finally {
    sendButton.disabled = false;
    newChat.disabled = false;
    sendButton.innerHTML = "SEND <span>↗</span>";
    input.focus();
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  sendMessage(input.value);
});

input.addEventListener("input", () => {
  input.style.height = "auto";
  input.style.height = `${Math.min(input.scrollHeight, 100)}px`;
});

input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    form.requestSubmit();
  }
});

document.querySelectorAll(".prompts button").forEach((button) => {
  button.addEventListener("click", () => sendMessage(button.dataset.prompt));
});

newChat.addEventListener("click", () => {
  localStorage.removeItem(conversationKey);
  window.location.reload();
});

async function restoreConversation() {
  if (!conversationId) return;
  try {
    const response = await fetch(`/conversations/${encodeURIComponent(conversationId)}`);
    if (!response.ok) throw new Error("Conversation unavailable");
    const data = await response.json();
    if (!data.messages.length) return;
    document.querySelector("#welcome")?.remove();
    suggestions.hidden = true;
    data.messages.forEach(({ role, content }) => addMessage(role, content));
  } catch {
    localStorage.removeItem(conversationKey);
    conversationId = null;
  }
}

restoreConversation();

