
import { useState, useRef } from "react";
import { askAssistant } from "../api";

// Convert URLs in AI responses into clickable links
function renderAnswerWithLinks(text) {
  const urlRegex = /https?:\/\/[^\s<>"']+/g;
  const parts = [];
  let lastIndex = 0;
  let match;
  let key = 0;

  while ((match = urlRegex.exec(text)) !== null) {
    const rawUrl = match[0];

    // Remove punctuation from the end of the URL
    const url = rawUrl.replace(/[.,!?;:)\]}]+$/, "");
    const punctuation = rawUrl.slice(url.length);

    parts.push(text.slice(lastIndex, match.index));

    if (url) {
      const isYouTube =
        /youtube\.com|youtu\.be/i.test(url);

      parts.push(
        <a
          key={key++}
          href={url}
          target="_blank"
          rel="noopener noreferrer"
          className="answer-link"
        >
          {isYouTube ? "▶ Watch on YouTube" : url}
        </a>
      );
    }

    parts.push(punctuation);
    lastIndex = match.index + rawUrl.length;
  }

  parts.push(text.slice(lastIndex));

  return parts;
}

export default function Home() {
  const [query, setQuery] = useState("");
  const [answer, setAnswer] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState(null);
  const inputRef = useRef(null);

  const handleSubmit = async () => {
    const trimmed = query.trim();
    if (!trimmed || isLoading) return;

    setIsLoading(true);
    setErrorMsg(null);

    try {
      const reply = await askAssistant(trimmed);
      setAnswer(reply);
    } catch {
      setErrorMsg(
        "Couldn't reach the assistant — try again in a moment."
      );
    } finally {
      setIsLoading(false);
      inputRef.current?.focus();
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter") handleSubmit();
  };

  return (
    <>
      <header className="hero">
        <span className="eyebrow">Household AI Assistant</span>

        <h1 className="hero-title">
          Ask your home
          <br />
          anything.
        </h1>

        <p className="hero-subtitle">
          Food safety, appliances, or energy saving — ask in plain
          language and get a recommendation back.
        </p>
      </header>

      <section className="switchboard">
        <div className="query-bar">
          <input
            ref={inputRef}
            className="query-input"
            type="text"
            placeholder="e.g. My fridge is making a loud humming noise"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={handleKeyDown}
          />

          <button
            className="query-submit"
            onClick={handleSubmit}
            disabled={isLoading}
          >
            {isLoading ? "Thinking…" : "Ask"}
          </button>
        </div>

        {errorMsg && (
          <p className="fallback-note">{errorMsg}</p>
        )}

        {answer && !errorMsg && (
          <div className="answer-card">
            <span className="answer-label">
              Recommendation
            </span>

            <p className="answer-text">
              {renderAnswerWithLinks(answer)}
            </p>
          </div>
        )}
      </section>
    </>
  );
}
