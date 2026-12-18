
import { useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000/ask";

const modules = [
  {
    id: "sanskrit",
    icon: "अ",
    title: "Learn Sanskrit",
    description: "Start with the alphabet, pronunciation, vocabulary and grammar.",
    category: "LANGUAGE LEARNING",
    status: "Coming soon",
  },
  {
    id: "books",
    icon: "📖",
    title: "Explore Books",
    description: "Discover the teachings and stories of India's classical literature.",
    category: "SACRED LITERATURE",
    status: "Explore collection",
  },
  {
    id: "ask",
    icon: "✦",
    title: "Ask AI",
    description: "Ask questions and explore answers grounded in your literature collection.",
    category: "AI KNOWLEDGE ASSISTANT",
    status: "Available now",
  },
  {
    id: "quizzes",
    icon: "✎",
    title: "Tests & Quizzes",
    description: "Test your understanding through interactive questions and assessments.",
    category: "PRACTICE & ASSESSMENT",
    status: "Coming soon",
  },
  {
    id: "kids",
    icon: "🌱",
    title: "Kids Section",
    description: "A friendly learning space with simple lessons, stories and activities.",
    category: "YOUNG LEARNERS",
    status: "Coming soon",
  },
  {
    id: "visual",
    icon: "◉",
    title: "Visual Learning",
    description: "Learn through illustrations, videos and visual storytelling.",
    category: "LEARN VISUALLY",
    status: "Coming soon",
  },
];

const books = [
  {
    id: "gita",
    title: "Bhagavad Gita",
    subtitle: "The song of the Divine",
    description:
      "Explore the teachings of Krishna to Arjuna through questions and answers grounded in the collected Gita dataset.",
    chapters: "18 Chapters",
    status: "Available now",
    available: true,
    symbol: "गीता",
  },
  {
    id: "ramayana",
    title: "Ramayana",
    subtitle: "The journey of Lord Rama",
    description:
      "Discover the story, values and teachings of the Ramayana.",
    chapters: "7 Kandas",
    status: "Coming soon",
    available: false,
    symbol: "राम",
  },
  {
    id: "mahabharata",
    title: "Mahabharata",
    subtitle: "The great Indian epic",
    description:
      "Explore the great epic, its characters, stories and philosophical teachings.",
    chapters: "18 Parvas",
    status: "Coming soon",
    available: false,
    symbol: "भारत",
  },
];

function App() {
  const [page, setPage] = useState("home");
  const [question, setQuestion] = useState("");
  const [answerData, setAnswerData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function navigate(target) {
    setPage(target);
    setError("");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  async function handleAsk(event) {
    event.preventDefault();

    if (!question.trim()) {
      setError("Please enter a question first.");
      return;
    }

    setLoading(true);
    setError("");
    setAnswerData(null);

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Accept: "application/json",
        },
        body: JSON.stringify({
          question: question.trim(),
          language: "English",
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to process your question."
        );
      }

      setAnswerData(data);
    } catch (err) {
      setError(
        err.message === "Failed to fetch"
          ? "Cannot connect to the backend. Make sure your FastAPI server is running."
          : err.message
      );
    } finally {
      setLoading(false);
    }
  }

  function selectExample(example) {
    setQuestion(example);
    setAnswerData(null);
    setError("");
  }

  function openBook(book) {
    if (book.available) {
      navigate("ask");
      setQuestion(
        "Summarize the main teachings of Bhagavad Gita Chapter 2 in simple English."
      );
      setAnswerData(null);
    }
  }
  
  return (
    <div className="app">
      <header className="navbar">
        <button className="brand" onClick={() => navigate("home")}>
          <span className="brand-symbol">ॐ</span>
          <span>
            <strong>Sanskrit</strong>
            <small>LANGUAGE & LITERATURE</small>
          </span>
        </button>

        <nav className="nav-links">
          <button
            className={page === "home" ? "active" : ""}
            onClick={() => navigate("home")}
          >
            Dashboard
          </button>
          <button
            className={page === "books" ? "active" : ""}
            onClick={() => navigate("books")}
          >
            Books
          </button>
          <button
            className={page === "ask" ? "active" : ""}
            onClick={() => navigate("ask")}
          >
            Ask AI
          </button>
        </nav>

        <button
          className="profile-button"
          onClick={() => navigate("profile")}
          title="My profile"
        >
          <span>👤</span> My Profile
        </button>
      </header>

      <main>
        {page === "home" && (
          <Dashboard
            navigate={navigate}
            modules={modules}
          />
        )}

        {page === "ask" && (
          <AskAI
            question={question}
            setQuestion={setQuestion}
            answerData={answerData}
            loading={loading}
            error={error}
            handleAsk={handleAsk}
            selectExample={selectExample}
            navigate={navigate}
            setAnswerData={setAnswerData}
            setError={setError}
          />
        )}

        {page === "books" && (
          <BooksPage books={books} openBook={openBook} />
        )}

        {page === "sanskrit" && (
          <FeaturePage
            symbol="अ"
            eyebrow="LANGUAGE LEARNING"
            title="Begin your Sanskrit journey."
            description="Learn Sanskrit step by step, from its beautiful alphabet to vocabulary, pronunciation and grammar."
            features={[
              "Sanskrit alphabet and vowels",
              "Consonants and pronunciation",
              "Everyday Sanskrit vocabulary",
              "Basic grammar and sentence formation",
              "Reading and writing practice",
            ]}
          />
        )}

        {page === "quizzes" && (
          <FeaturePage
            symbol="✎"
            eyebrow="PRACTICE & ASSESSMENT"
            title="Learn, practise and test yourself."
            description="Assess your understanding of Sanskrit language and classical literature through interactive quizzes."
            features={[
              "Sanskrit vocabulary quizzes",
              "Book and chapter-based tests",
              "Multiple-choice questions",
              "Scores and performance history",
              "Achievements and learning milestones",
            ]}
          />
        )}

        {page === "kids" && (
          <FeaturePage
            symbol="🌱"
            eyebrow="YOUNG LEARNERS"
            title="A little world of learning."
            description="A simple, engaging learning experience designed for children and beginners."
            features={[
              "Sanskrit alphabet activities",
              "Simple words and meanings",
              "Stories from Indian literature",
              "Picture-based learning",
              "Fun quizzes and activities",
            ]}
          />
        )}

        {page === "visual" && (
          <FeaturePage
            symbol="◉"
            eyebrow="VISUAL LEARNING"
            title="See the stories. Understand the wisdom."
            description="Explore Sanskrit and classical literature through visual and multimedia learning resources."
            features={[
              "Illustrated Sanskrit vocabulary",
              "Visual explanations of concepts",
              "Educational videos",
              "Story-based visual learning",
              "Learning resources for children and beginners",
            ]}
          />
        )}

        {page === "progress" && (
          <FeaturePage
            symbol="✧"
            eyebrow="YOUR LEARNING JOURNEY"
            title="Your progress, all in one place."
            description="Track completed lessons, quiz results, achievements and your learning history as you use the platform."
            features={[
              "Lessons completed",
              "Books and chapters explored",
              "Quiz scores and test history",
              "Learning milestones",
              "Achievements and certificates",
            ]}
          />
        )}

        {page === "profile" && (
          <FeaturePage
            symbol="ॐ"
            eyebrow="PERSONAL SPACE"
            title="Your Sanskrit learning profile."
            description="Your personal account will bring together your details, learning preferences and progress."
            features={[
              "Personal information",
              "Account and login settings",
              "Learning preferences",
              "Saved books and activities",
              "Progress and achievements",
            ]}
          />
        )}
      </main>

      <footer>
        <div className="footer-brand">ॐ Sanskrit Literature RAG</div>
        <p>Exploring ancient knowledge through modern technology.</p>
      </footer>
    </div>
  );
}

function Dashboard({ navigate, modules }) {
  return (
    <>
      <section className="dashboard-welcome">
        <div className="welcome-copy">
          <span className="eyebrow">YOUR PERSONAL LEARNING SPACE</span>
          <h1>
            Welcome to your
            <br />
            <span>Sanskrit journey.</span>
          </h1>
          <p>
            Explore an ancient world of language, literature and wisdom.
            Learn at your own pace and discover something meaningful every day.
          </p>
          <button
            className="primary-link"
            onClick={() => navigate("books")}
          >
            Explore the library <span>→</span>
          </button>
        </div>

        <div className="welcome-art">
          <div className="welcome-ring ring-one"></div>
          <div className="welcome-ring ring-two"></div>
          <span className="welcome-om">ॐ</span>
          <span className="welcome-sanskrit">विद्या ददाति विनयम्</span>
          <small>Knowledge brings humility</small>
        </div>
      </section>

      <section className="dashboard-content">
        <div className="dashboard-heading">
          <div>
            <span className="eyebrow">EXPLORE & LEARN</span>
            <h2>What would you like to explore?</h2>
            <p>Choose a learning space to begin.</p>
          </div>
        </div>

        <div className="module-grid">
          {modules.map((module) => (
            <button
              className={`module-card module-${module.id}`}
              key={module.id}
              onClick={() => navigate(module.id)}
            >
              <div className="module-card-top">
                <span className="module-symbol">{module.icon}</span>
                <span className="module-arrow">↗</span>
              </div>
              <span className="module-category">{module.category}</span>
              <h3>{module.title}</h3>
              <p>{module.description}</p>
              <span
                className={`module-status ${
                  module.status === "Available now" ? "available" : ""
                }`}
              >
                {module.status}
              </span>
            </button>
          ))}
        </div>

        <section className="dashboard-lower">
          <div className="library-highlight">
            <div>
              <span className="eyebrow">FEATURED COLLECTION</span>
              <h2>Begin with the Bhagavad Gita.</h2>
              <p>
                Explore its teachings through your locally powered
                Sanskrit literature RAG assistant.
              </p>
              <button
                className="text-link"
                onClick={() => navigate("books")}
              >
                Explore the collection →
              </button>
            </div>
            <div className="gita-art">
              <span>श्रीमद्भगवद्गीता</span>
              <strong>गीता</strong>
              <small>ज्ञान · कर्म · भक्ति</small>
            </div>
          </div>

          <div className="progress-highlight">
            <span className="eyebrow">YOUR PROGRESS</span>
            <h2>Your journey starts here.</h2>
            <p>
              Your learning history and achievements will appear here
              as you complete lessons and activities.
            </p>
            <button
              className="text-link"
              onClick={() => navigate("progress")}
            >
              View my progress →
            </button>
          </div>
        </section>
      </section>
    </>
  );
}

function BooksPage({ books, openBook }) {
  return (
    <section className="inner-page">
      <div className="inner-page-heading">
        <span className="eyebrow">THE CLASSICAL LIBRARY</span>
        <h1>Explore the world of <span>Sanskrit literature.</span></h1>
        <p>
          Discover timeless books, their teachings, stories and knowledge.
        </p>
      </div>

      <div className="book-grid">
        {books.map((book) => (
          <article className="book-card" key={book.id}>
            <div className={`book-cover book-${book.id}`}>
              <span>श्रीमद्</span>
              <strong>{book.symbol}</strong>
              <small>{book.subtitle}</small>
            </div>
            <div className="book-details">
              <span className="eyebrow">{book.chapters}</span>
              <h2>{book.title}</h2>
              <p>{book.description}</p>
              <span
                className={`module-status ${
                  book.available ? "available" : ""
                }`}
              >
                {book.status}
              </span>
              <button
                className="book-action"
                disabled={!book.available}
                onClick={() => openBook(book)}
              >
                {book.available ? "Start exploring →" : "Coming soon"}
              </button>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}

function FeaturePage({ symbol, eyebrow, title, description, features }) {
  return (
    <section className="inner-page feature-page">
      <div className="feature-page-art">{symbol}</div>
      <div className="inner-page-heading">
        <span className="eyebrow">{eyebrow}</span>
        <h1>{title}</h1>
        <p>{description}</p>
      </div>

      <div className="feature-roadmap">
        <span className="eyebrow">PLANNED LEARNING FEATURES</span>
        {features.map((feature, index) => (
          <div className="roadmap-item" key={feature}>
            <span>{String(index + 1).padStart(2, "0")}</span>
            <p>{feature}</p>
            <span className="roadmap-status">Planned</span>
          </div>
        ))}
      </div>

      <p className="feature-note">
        This section is part of the planned application. Its learning
        activities will be implemented in upcoming development stages.
      </p>
    </section>
  );
}

function AskAI({
  question,
  setQuestion,
  answerData,
  loading,
  error,
  handleAsk,
  selectExample,
  navigate,
  setAnswerData,
  setError,
}) {
  const examples = [
    "Explain Bhagavad Gita Chapter 2 Verse 47 in simple English.",
    "What is Karma Yoga according to the Bhagavad Gita?",
    "Summarize the main teachings of Bhagavad Gita Chapter 2.",
  ];

  return (
    <section className="ask-section" id="ask">
      <button className="back-link" onClick={() => navigate("home")}>
        ← Back to dashboard
      </button>

      <div className="section-heading">
        <span className="eyebrow">YOUR LEARNING SPACE</span>
        <h2>Ask the wisdom of the texts.</h2>
        <p>
          Ask a question about the Bhagavad Gita and receive an answer
          generated using your local RAG system.
        </p>
      </div>

      <div className="question-panel">
        <form onSubmit={handleAsk}>
          <label htmlFor="question">What would you like to learn?</label>
          <textarea
            id="question"
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            placeholder="For example: Explain Bhagavad Gita Chapter 2 Verse 47 in simple English..."
            rows={4}
            disabled={loading}
          />

          <div className="form-footer">
            <span className="language-label">
              Response language: <strong>English</strong>
            </span>
            <button
              type="submit"
              className="ask-button"
              disabled={loading || !question.trim()}
            >
              {loading ? "Generating..." : "Ask Sanskrit AI"}
              {!loading && <span>→</span>}
            </button>
          </div>
        </form>

        {error && <div className="error-message" role="alert">{error}</div>}

        {loading && (
          <div className="loading-message">
            <div className="loader"></div>
            <div>
              <strong>Searching your Sanskrit literature collection...</strong>
              <p>Retrieving relevant passages and generating your answer.</p>
            </div>
          </div>
        )}
      </div>

      {!answerData && !loading && (
        <div className="examples">
          <span>TRY ASKING</span>
          <div className="example-list">
            {examples.map((example) => (
              <button
                key={example}
                type="button"
                onClick={() => selectExample(example)}
              >
                {example} <span>↗</span>
              </button>
            ))}
          </div>
        </div>
      )}

      {answerData && (
        <section className="result-section" aria-live="polite">
          <div className="result-header">
            <div>
              <span className="eyebrow">YOUR AI RESPONSE</span>
              <h3>Answer</h3>
            </div>
            <span className={`result-status ${answerData.status}`}>
              {answerData.status?.replaceAll("_", " ")}
            </span>
          </div>

          <div className="answer-card">
            <div className="answer-question">
              <span>YOUR QUESTION</span>
              <p>{answerData.question}</p>
            </div>
            <div className="answer-content">{answerData.answer}</div>
            {answerData.reference_validation && (
              <div className="validation-note">
                {answerData.reference_validation.valid
                  ? "✓ References validated"
                  : "⚠ Reference validation warning"}
              </div>
            )}
          </div>

          <div className="sources-section">
            <h3>Retrieved source passages</h3>
            <p className="source-description">
              These are the passages retrieved by your RAG pipeline.
            </p>

            {answerData.sources?.length > 0 ? (
              <div className="source-grid">
                {answerData.sources.map((source, index) => (
                  <article
                    className="source-card"
                    key={`${source.chapter}-${source.verse}-${index}`}
                  >
                    <span className="source-number">
                      SOURCE {String(index + 1).padStart(2, "0")}
                    </span>
                    <h4>Bhagavad Gita {source.chapter}.{source.verse}</h4>
                    <p>{source.translator || "Translator unavailable"}</p>
                    <span className="source-language">
                      {source.language || "English"}
                    </span>
                  </article>
                ))}
              </div>
            ) : (
              <p className="no-sources">
                No source passages were returned for this question.
              </p>
            )}
          </div>

          <button
            className="ask-another"
            onClick={() => {
              setAnswerData(null);
              setQuestion("");
              setError("");
            }}
          >
            Ask another question →
          </button>
        </section>
      )}
    </section>
  );
}

export default App;
