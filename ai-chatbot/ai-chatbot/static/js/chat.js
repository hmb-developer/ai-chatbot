/* chat.js — handles all frontend chat logic */

const messagesWrap = document.getElementById('messages');
const userInput    = document.getElementById('user-input');
const sendBtn      = document.getElementById('send-btn');
const engineLabel  = document.getElementById('engine-label');

let turn = 0;

// ── Auto-resize textarea ──────────────────────────────────────────────
userInput.addEventListener('input', () => {
  userInput.style.height = 'auto';
  userInput.style.height = Math.min(userInput.scrollHeight, 140) + 'px';
});

// ── Enter to send ─────────────────────────────────────────────────────
userInput.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

// ── New chat button ───────────────────────────────────────────────────
document.getElementById('new-chat-btn').addEventListener('click', async () => {
  await fetch('/reset', { method: 'POST' });
  messagesWrap.innerHTML = '';
  turn = 0;
  appendWelcome();
});

// ── Chip click ────────────────────────────────────────────────────────
function sendChip(btn) {
  userInput.value = btn.textContent;
  sendMessage();
}

// ── Core send ─────────────────────────────────────────────────────────
async function sendMessage() {
  const text = userInput.value.trim();
  if (!text) return;

  // Remove welcome card on first real message
  const welcome = messagesWrap.querySelector('.welcome-card');
  if (welcome) welcome.remove();

  appendBubble('user', text);
  userInput.value = '';
  userInput.style.height = 'auto';
  sendBtn.disabled = true;

  // Typing indicator
  const typingEl = appendTyping();

  try {
    const res = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text }),
    });
    const data = await res.json();
    typingEl.remove();

    if (data.error) {
      appendBubble('bot', '⚠️ ' + data.error);
    } else {
      appendBubble('bot', data.reply, data.engine);
      engineLabel.textContent = data.engine;
      turn = data.turn;
    }
  } catch (err) {
    typingEl.remove();
    appendBubble('bot', '⚠️ Connection error. Is the server running?');
  } finally {
    sendBtn.disabled = false;
    userInput.focus();
  }
}

// ── DOM helpers ───────────────────────────────────────────────────────
function appendBubble(role, text, engine = null) {
  const row = document.createElement('div');
  row.className = `msg-row ${role}`;

  const avatar = document.createElement('div');
  avatar.className = 'avatar';
  avatar.textContent = role === 'user' ? '🧑' : '🤖';

  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.textContent = text;

  if (engine) {
    const tag = document.createElement('span');
    tag.className = 'engine-tag';
    tag.textContent = `via ${engine}`;
    bubble.appendChild(tag);
  }

  row.appendChild(avatar);
  row.appendChild(bubble);
  messagesWrap.appendChild(row);
  scrollBottom();
  return row;
}

function appendTyping() {
  const row = document.createElement('div');
  row.className = 'msg-row bot';
  row.innerHTML = `
    <div class="avatar">🤖</div>
    <div class="bubble" style="padding:0">
      <div class="typing-dots">
        <span></span><span></span><span></span>
      </div>
    </div>`;
  messagesWrap.appendChild(row);
  scrollBottom();
  return row;
}

function appendWelcome() {
  const card = document.createElement('div');
  card.className = 'welcome-card';
  card.innerHTML = `
    <div class="welcome-icon">🤖</div>
    <h2>Hello! I'm Nexus</h2>
    <p>An AI chatbot built with Python. I use a custom NLP engine with TF-IDF matching, intent classification, and entity extraction — or OpenAI GPT when an API key is provided.</p>
    <div class="suggestion-chips">
      <button class="chip" onclick="sendChip(this)">What can you do?</button>
      <button class="chip" onclick="sendChip(this)">How do you work?</button>
      <button class="chip" onclick="sendChip(this)">Tell me a joke</button>
      <button class="chip" onclick="sendChip(this)">Hello!</button>
    </div>`;
  messagesWrap.appendChild(card);
}

function scrollBottom() {
  messagesWrap.scrollTop = messagesWrap.scrollHeight;
}
