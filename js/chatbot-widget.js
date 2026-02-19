(function() {
  // ---- Chat button ----
  const chatBtn = document.createElement("button");
  chatBtn.id = "chat-btn";
  chatBtn.textContent = "💬";
  Object.assign(chatBtn.style, {
    position: "fixed",
    bottom: "25px",
    right: "25px",
    width: "65px",
    height: "65px",
    borderRadius: "50%",
    background: "linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)",
    color: "#fff",
    border: "none",
    cursor: "pointer",
    fontSize: "32px",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    zIndex: "9999",
    boxShadow: "0 6px 18px rgba(0,0,0,0.35)",
    transition: "transform 0.2s",
  });
  chatBtn.onmouseover = () => chatBtn.style.transform = "scale(1.1)";
  chatBtn.onmouseout = () => chatBtn.style.transform = "scale(1)";
  document.body.appendChild(chatBtn);

  // ---- Chat window ----
  const chatWindow = document.createElement("div");
  chatWindow.id = "chat-window";
  Object.assign(chatWindow.style, {
    position: "fixed",
    bottom: "100px",
    right: "25px",
    width: "360px",
    height: "480px",
    borderRadius: "15px",
    backgroundColor: "#fff",
    display: "none",
    flexDirection: "column",
    overflow: "hidden",
    zIndex: "9999",
    boxShadow: "0 12px 36px rgba(0,0,0,0.4)",
    fontFamily: "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif"
  });
  document.body.appendChild(chatWindow);

  // ---- Header ----
  const header = document.createElement("div");
  header.textContent = "University Chatbot";
  Object.assign(header.style, {
    background: "linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)",
    color: "#fff",
    fontWeight: "bold",
    fontSize: "16px",
    padding: "12px 15px",
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    boxShadow: "0 2px 6px rgba(0,0,0,0.2)"
  });
  const closeBtn = document.createElement("span");
  closeBtn.textContent = "✖";
  Object.assign(closeBtn.style, {cursor: "pointer", fontWeight:"bold"});
  closeBtn.onclick = () => { chatWindow.style.display = "none"; };
  header.appendChild(closeBtn);
  chatWindow.appendChild(header);

  // ---- Messages area ----
  const chatMessages = document.createElement("div");
  Object.assign(chatMessages.style, {
    flex: "1",
    padding: "15px",
    overflowY: "auto",
    backgroundColor: "#f5f7fa",
    display: "flex",
    flexDirection: "column"
  });
  chatWindow.appendChild(chatMessages);

  // ---- Input area ----
  const chatInputWrapper = document.createElement("div");
  Object.assign(chatInputWrapper.style, {
    display: "flex",
    borderTop: "1px solid #ddd",
    padding: "10px",
    backgroundColor: "#fff"
  });
  chatWindow.appendChild(chatInputWrapper);

  const inputBox = document.createElement("input");
  inputBox.placeholder = "Type a message...";
  Object.assign(inputBox.style, {
    flex: "1",
    padding: "10px 12px",
    border: "1px solid #ccc",
    borderRadius: "8px",
    outline: "none",
    fontSize: "14px",
    transition: "border-color 0.2s"
  });
  inputBox.onfocus = () => inputBox.style.borderColor = "#4facfe";
  inputBox.onblur = () => inputBox.style.borderColor = "#ccc";
  chatInputWrapper.appendChild(inputBox);

  const sendBtn = document.createElement("button");
  sendBtn.textContent = "Send";
  Object.assign(sendBtn.style, {
    marginLeft: "8px",
    padding: "10px 15px",
    border: "none",
    background: "linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)",
    color: "#fff",
    borderRadius: "8px",
    cursor: "pointer",
    fontWeight: "bold",
    transition: "transform 0.2s"
  });
  sendBtn.onmouseover = () => sendBtn.style.transform = "scale(1.05)";
  sendBtn.onmouseout = () => sendBtn.style.transform = "scale(1)";
  chatInputWrapper.appendChild(sendBtn);

  // ---- Toggle chat window ----
  chatBtn.addEventListener("click", () => {
    chatWindow.style.display = chatWindow.style.display === "flex" ? "none" : "flex";
    chatWindow.style.flexDirection = "column";
  });

  // ---- WebSocket ----
  const ws = new WebSocket("ws://127.0.0.1:8000/ws/chat"); // replace with your WS server

  // ---- Typing indicator ----
  let typingDiv = null;
  function showTyping() {
    if(typingDiv) return;
    typingDiv = document.createElement("div");
    typingDiv.innerHTML = `<span style="font-size:14px;color:#666;">Bot is typing...</span>`;
    Object.assign(typingDiv.style, {
      alignSelf: "flex-start",
      marginBottom: "10px",
      fontStyle: "italic"
    });
    chatMessages.appendChild(typingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }
  function hideTyping() {
    if(typingDiv) { chatMessages.removeChild(typingDiv); typingDiv = null; }
  }

  ws.onmessage = (event) => {
    if(event.data === "[DONE]") return;
    hideTyping();

    const msgDiv = document.createElement("div");
    msgDiv.innerHTML = event.data;  // render HTML safely
    Object.assign(msgDiv.style, {
      alignSelf: "flex-start",
      backgroundColor: "#e4e6eb",
      color: "#333",
      padding: "10px 14px",
      borderRadius: "15px",
      marginBottom: "10px",
      maxWidth: "80%",
      animation: "fadeIn 0.3s ease",
      wordWrap: "break-word"
    });
    chatMessages.appendChild(msgDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
  };

  function sendMessage() {
    const msg = inputBox.value.trim();
    if(!msg) return;

    // User bubble
    const msgDiv = document.createElement("div");
    msgDiv.textContent = msg;
    Object.assign(msgDiv.style, {
      alignSelf: "flex-end",
      backgroundColor: "#4facfe",
      color: "#fff",
      padding: "10px 14px",
      borderRadius: "15px",
      marginBottom: "10px",
      maxWidth: "80%",
      wordBreak: "break-word",
      animation: "fadeIn 0.3s ease"
    });
    chatMessages.appendChild(msgDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    inputBox.value = "";

    showTyping();
    ws.send(JSON.stringify({question: msg}));
  }

  sendBtn.addEventListener("click", sendMessage);
  inputBox.addEventListener("keypress", (e) => { if(e.key === "Enter") sendMessage(); });

  // ---- CSS Animation ----
  const style = document.createElement("style");
  style.textContent = `
    @keyframes fadeIn { from {opacity:0; transform:translateY(5px);} to {opacity:1; transform:translateY(0);} }
  `;
  document.head.appendChild(style);
})();
