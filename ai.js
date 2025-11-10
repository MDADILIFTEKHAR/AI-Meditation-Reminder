async function sendMessage() {
  const input = document.getElementById("user-input");
  const chatBox = document.getElementById("chat-box");
  const message = input.value.trim();
  if (!message) return;

  chatBox.innerHTML += `<div class='text-right text-indigo-700 mb-2'><b>You:</b> ${message}</div>`;
  input.value = "";

  const response = await fetch("/ask_ai", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question: message })
  });

  const data = await response.json();
  chatBox.innerHTML += `<div class='text-left text-gray-700 mb-2'><b>AI:</b> ${data.answer}</div>`;
  chatBox.scrollTop = chatBox.scrollHeight;
}
