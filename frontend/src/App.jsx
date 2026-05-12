import { useState } from "react";
import axios from "axios";
import "./App.css";

function App() {
  const [messages, setMessages] = useState([
    { type: "bot", text: "Hello, upload PDFs and ask anything." },
  ]);

  const [question, setQuestion] = useState("");
  const [selectedFile, setSelectedFile] = useState(null);

  const uploadPDF = async () => {
    if (!selectedFile) return alert("Select a PDF first");

    const formData = new FormData();
    formData.append("file", selectedFile);

    const res = await axios.post(
      "http://127.0.0.1:8000/upload",
      formData
    );

    alert(`Uploaded successfully. Chunks: ${res.data.chunks}`);
  };

  const askQuestion = async () => {
    if (!question.trim()) return;

    const userQuestion = question;

    setMessages((prev) => [
      ...prev,
      { type: "user", text: userQuestion },
    ]);

    setQuestion("");

    const res = await axios.post(
      "http://127.0.0.1:8000/ask",
      {
        question: userQuestion,
      }
    );

    setMessages((prev) => [
      ...prev,
      {
        type: "bot",
        text: res.data.answer,
      },
    ]);
  };

  return (
    <div className="app">
      <div className="sidebar">
        <h2>Your documents</h2>

        <div className="upload-box">
          <input
            type="file"
            accept=".pdf"
            onChange={(e) => setSelectedFile(e.target.files[0])}
          />

          <button onClick={uploadPDF}>Process PDF</button>
        </div>

        {selectedFile && (
          <div className="file-item">
            {selectedFile.name}
          </div>
        )}
      </div>

      <div className="chat-container">
        <h1>Chat with PDFs 📚</h1>

        <div className="input-row">
         <input
  value={question}
  onChange={(e) => setQuestion(e.target.value)}
  onKeyDown={(e) => {
    if (e.key === "Enter") {
      askQuestion();
    }
  }}
  placeholder="Ask a question..."
/>

          <button onClick={askQuestion}>
            Send
          </button>
        </div>

        <div className="messages">
          {messages.map((msg, index) => (
            <div
              key={index}
              className={`message ${msg.type}`}
            >
              {msg.text}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default App;