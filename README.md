# 🕉️ Granthasetu – Sanskrit Literature RAG Model Using Large Language Models

<p align="center">
  <strong>A multilingual, evidence-grounded AI system for exploring Sanskrit language and literature.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-blue?logo=python" alt="Python 3.11">
  <img src="https://img.shields.io/badge/NLP-Multilingual-orange" alt="NLP">
  <img src="https://img.shields.io/badge/Architecture-RAG-purple" alt="RAG">
  <img src="https://img.shields.io/badge/LLM-Qwen%202.5-green" alt="Qwen 2.5">
  <img src="https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi" alt="FastAPI">
  <img src="https://img.shields.io/badge/Status-In%20Development-yellow" alt="Development status">
</p>

---

## 📖 About the Project

**Granthasetu** is an AI-powered Sanskrit language and literature project based on Retrieval-Augmented Generation (RAG) and Large Language Models (LLMs).

The project aims to make Sanskrit literature more accessible through an intelligent question-answering and learning platform.

Unlike a general-purpose chatbot that can generate answers from unrestricted model knowledge, Granthasetu is designed to retrieve relevant information from its own collected literature dataset and use that information as evidence for generating responses.

The current implementation focuses on the **Bhagavad Gita**, using Sanskrit verses and their English and Hindi translations.

The application is being developed to support English, Hindi, and Sanskrit content, with a long-term vision of providing an interactive platform for exploring Sanskrit language and classical Indian literature.

## 🎯 Project Objectives

- Develop a multilingual retrieval system for Sanskrit literature.
- Collect, preprocess, and organize Sanskrit verses and their translations.
- Generate semantic embeddings for multilingual textual data.
- Implement hybrid retrieval using semantic similarity and keyword matching.
- Integrate a locally running Large Language Model for answer generation.
- Ground generated answers in retrieved literature passages.
- Reduce unsupported responses through evidence checks and abstention logic.
- Develop a user-friendly frontend connected to a FastAPI backend.
- Build a foundation for Sanskrit language learning and literature exploration.

## ✨ Key Features

### Implemented

- Multilingual literature dataset preparation.
- Sanskrit, English, and Hindi text handling.
- Text preprocessing and chunk creation.
- Multilingual embedding generation.
- Hybrid semantic and keyword retrieval.
- Concept-based query expansion.
- Chapter and verse-based retrieval.
- Duplicate result filtering.
- Local LLM integration using Ollama.
- Evidence-based answer generation.
- Retrieval confidence checks and abstention handling.
- Reference validation.
- FastAPI backend with question-answering endpoint.
- Initial frontend-to-backend integration.

### Planned / Under Development

- User registration and login.
- Sanskrit language learning modules.
- Literature learning sections.
- Bhagavad Gita, Ramayana, and Mahabharata exploration.
- Interactive quizzes and assessments.
- Kids' learning section.
- Visual learning resources.
- User progress tracking and achievements.
- Expanded multilingual evaluation and datasets.

*The planned features are not all implemented in the current version.*

---

## 🏛️ Current Dataset

The initial dataset focuses on the Bhagavad Gita.

| Dataset component | Records |
|---|---:|
| Sanskrit verses | 701 |
| English translations | 3,505 |
| Hindi translations | 1,402 |
| **Total processed chunks** | **5,608** |

The processed records are organized with metadata such as:

- Chunk ID
- Chapter number
- Verse number
- Language
- Translator
- Text content
- Additional metadata

### Language distribution

| Language group | Records |
|---|---:|
| English and Sanskrit | 4,206 |
| Hindi | 1,402 |
| **Total** | **5,608** |

The current dataset provides the textual foundation for multilingual retrieval and evidence-grounded answer generation.

> Dataset redistribution is subject to the licenses and permissions of the original source material and translations. Consult the applicable source terms before redistributing the data.

---

## 🧠 System Architecture

Granthasetu follows a Retrieval-Augmented Generation architecture.

```text
              USER QUESTION
                    |
                    v
          FRONTEND INTERFACE
                    |
                    v
             FASTAPI BACKEND
                    |
                    v
          QUESTION PROCESSING
                    |
                    v
          MULTILINGUAL RETRIEVAL
                    |
          +---------+---------+
          |                   |
          v                   v
    SEMANTIC SEARCH       KEYWORD SEARCH
          |                   |
          +---------+---------+
                    |
                    v
           HYBRID RANKING
                    |
                    v
          RELEVANT PASSAGES
                    |
                    v
          EVIDENCE PREPARATION
                    |
                    v
          PROMPT CONSTRUCTION
                    |
                    v
          LOCAL OLLAMA LLM
             QWEN 2.5
                    |
                    v
          ANSWER VALIDATION
                    |
                    v
          GENERATED RESPONSE
                    |
                    v
             USER INTERFACE
```

### 1. Data Collection

Sanskrit verses and their translations are collected from the selected literature sources.

### 2. Data Preprocessing

The collected content is cleaned, standardized, organized, and associated with relevant metadata.

### 3. Chunking

The processed literature is divided into searchable text records while preserving chapter, verse, language, and translator information.

### 4. Embedding Generation

The text records are converted into numerical vector representations using multilingual embedding models.

### 5. Hybrid Retrieval

The retrieval system combines semantic similarity and keyword matching to identify relevant passages.

### 6. Evidence Preparation

The retrieved passages are formatted with their associated source information.

### 7. Prompt Construction

A structured prompt is created containing the user's question and retrieved evidence.

### 8. Local LLM Generation

The prompt is sent to a locally running Qwen 2.5 model through Ollama.

### 9. Validation and Response

The generated response is checked for evidence availability, reference consistency, and generation status before being returned through the API.

---

## 🛠️ Technology Stack

| Category | Technology |
|---|---|
| Programming language | Python 3.11 |
| NLP | Natural Language Processing |
| Embedding framework | Sentence Transformers |
| English/Sanskrit embeddings | `Bheri/ithasa-labse-en-sa` |
| Hindi embeddings | `sentence-transformers/LaBSE` |
| Language model | Qwen 2.5 1.5B |
| Local LLM runtime | Ollama |
| Backend framework | FastAPI |
| ASGI server | Uvicorn |
| Frontend | HTML, CSS, JavaScript |
| Development environment | Visual Studio Code |
| Version control | Git and GitHub |

---

## 🔍 Retrieval Methodology

The retrieval system uses a hybrid approach combining semantic and keyword-based search.

### Semantic Search

Semantic search converts the user's question into an embedding and compares it with stored literature embeddings.

This allows the system to retrieve passages based on meaning rather than relying only on exact word matches.

### Keyword Search

Keyword matching identifies relevant terms and expressions in the literature.

This provides additional support for questions containing specific concepts, terminology, and references.

### Hybrid Scoring

The current retrieval configuration uses:

| Method | Weight |
|---|---:|
| Semantic similarity | 85% |
| Keyword matching | 15% |

The combined score is used to rank candidate passages.

### Concept-Based Query Expansion

The retrieval system also recognizes related expressions for selected concepts.

Examples include:

- Karma Yoga → path of action, yoga of action.
- Selfless action → selfless work, selfless service.
- Detachment → renouncing the fruits of actions, acting without attachment.
- Duty and action → obligatory duties, performing one's duty.

This helps retrieve relevant passages even when the user's wording differs from the wording of the original translation.

### Additional Retrieval Features

- Chapter filtering.
- Exact chapter and verse identification.
- Concept-specific retrieval support.
- Duplicate result removal.
- Language-specific embedding selection.
- Configurable retrieval result limits.

---

## 🤖 Local LLM and RAG Generation

Granthasetu uses **Qwen 2.5 1.5B** through Ollama for local answer generation.

The model receives the retrieved literature passages as evidence.

The generation pipeline includes:

1. Retrieval of relevant records.
2. Evidence preparation.
3. Prompt construction.
4. Local LLM inference.
5. Reference validation.
6. Response status handling.

### Evidence-Grounded Answering

The model is instructed to answer using the supplied evidence.

When sufficient supporting information is unavailable, the system can abstain rather than generate an unsupported response.

### Current Generation Configuration

| Parameter | Current configuration |
|---|---|
| Model | `qwen2.5:1.5b` |
| Runtime | Ollama |
| Context window | 4096 tokens |
| Temperature | 0.1 |
| Maximum generated tokens | 750 |
| Streaming | Disabled |

---

## ⚙️ Project Structure

The project is organized into separate components for data, retrieval, generation, backend, and frontend.

```text
Sanskrit-RAG-Project/
│
├── backend/
│   ├── main.py
│   └── requirements.txt
│
├── scripts/
│   ├── unified_multilingual_search.py
│   └── rag_generation.py
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── embeddings/
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── reports/
│   └── phase2_english_evaluation.json
│
├── .gitignore
├── README.md
└── requirements.txt
```

*This is the intended logical structure. Some folders and filenames may differ in the current local version. Refer to the actual repository contents for the authoritative structure.*

---

## 💻 Installation and Setup

### Prerequisites

Install the following software:

- Python 3.11
- Git
- Visual Studio Code
- Ollama
- A compatible local environment with sufficient RAM and storage

### Step 1: Clone the Repository

```bash
git clone https://github.com/shivkoli07/Sanskrit-RAG_LLM_Model-Project.git
```

Move into the project directory:

```bash
cd Sanskrit-RAG_LLM_Model-Project
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv311
```

Activate it on Windows PowerShell:

```powershell
.\.venv311\Scripts\Activate.ps1
```

### Step 3: Install Python Dependencies

If the repository contains a root `requirements.txt`:

```bash
pip install -r requirements.txt
```

If dependencies are documented separately, install the appropriate backend and NLP requirements.

### Step 4: Install and Run Ollama

Install Ollama from:

https://ollama.com/

Download the model:

```bash
ollama pull qwen2.5:1.5b
```

Run the model:

```bash
ollama run qwen2.5:1.5b
```

The generation script communicates with the local Ollama API:

```text
http://localhost:11434/api/generate
```

### Step 5: Prepare the Dataset and Embeddings

The processed dataset and embedding files are required by the retrieval script.

If these files are not included in the repository, prepare them using the project's data-processing and embedding-generation scripts.

The embedding models may require an initial download from Hugging Face.

### Step 6: Start the FastAPI Backend

From the project root:

```powershell
uvicorn backend.main:app --reload
```

The API should be available at:

```text
http://127.0.0.1:8000
```

### Step 7: Verify the Backend

Open:

- API root: http://127.0.0.1:8000/
- Health check: http://127.0.0.1:8000/health
- Swagger documentation: http://127.0.0.1:8000/docs

### Step 8: Start the Frontend

Open the `frontend` directory in VS Code and launch the frontend using the configured development method, such as the Live Server extension.

The current development setup uses:

```text
http://127.0.0.1:5500
```

Ensure that the frontend sends requests to the running FastAPI backend.

---

## 🔌 Backend API

The current FastAPI backend provides the following endpoints.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Checks API availability |
| GET | `/health` | Returns backend health status |
| POST | `/ask` | Accepts a question and returns a RAG-generated response |

### Example Request

```json
{
  "question": "What is Karma Yoga according to the Bhagavad Gita?",
  "language": "English"
}
```

### Example Response Structure

```json
{
  "answer": "Karma Yoga is the practice of performing one's duties without attachment to the results...",
  "sources": [],
  "status": "success"
}
```

*The response above illustrates the general structure. Actual response fields and source data depend on the backend implementation.*

---

## 🧪 Testing and Evaluation

The RAG pipeline has been evaluated using exact-verse questions, conceptual questions, chapter-specific queries, and unsupported questions.

### Initial English Evaluation

| Evaluation metric | Result |
|---|---:|
| Total tests | 6 |
| Generated answers | 4 |
| Abstentions | 2 |
| Execution errors | 0 |
| Chapter filtering | Passed |

### Retrieval Validation

The following questions were tested after implementing concept-based query expansion:

| Query category | Example | Result |
|---|---|---|
| Exact verse | What does BG 2.47 say? | Correct verse ranked first |
| Selfless action | What is the importance of selfless action? | Relevant passages retrieved |
| Karma Yoga | What is Karma Yoga? | Relevant passages retrieved |
| Detachment | Why act without attachment to results? | Relevant passages retrieved |
| Chapter filtering | Summarize Chapter 2 | Retrieved passages restricted to Chapter 2 |

### Example Retrieval Result

For the exact query:

`What does Chapter 2 Verse 47 say?`

The retrieval system ranked:

```text
BG 2.47 — Combined score: 0.9680
```

### Current Answer-Generation Evaluation

Recent frontend testing showed good answers for:

- Importance of selfless action.
- Meaning of Karma Yoga.
- Detachment from the fruits of action.

Chapter-level summarization still requires improvement, particularly in completeness, coverage of major teachings, and clarity.

---

## 🚧 Current Limitations

The current implementation is a working prototype and has some limitations:

- The current processed literature dataset focuses on the Bhagavad Gita.
- Ramayana and Mahabharata datasets are not yet integrated into the current retrieval pipeline.
- Chapter-level summaries need further improvement.
- Hindi and Sanskrit end-to-end answer quality requires broader evaluation.
- Generated answers may vary depending on retrieved evidence and local model limitations.
- The application frontend is still under development.
- User authentication, quizzes, and progress tracking are planned features.

---

## 🚀 Future Scope

The project can be extended in several directions.

### 1. Expanded Literature Dataset

Integrate additional Sanskrit literature, including:

- Ramayana.
- Mahabharata.
- Bhagavad Gita.
- Other classical Sanskrit texts.

### 2. Improved Multilingual Capabilities

Improve retrieval and answer generation for:

- Sanskrit.
- Hindi.
- English.

### 3. Sanskrit Learning Platform

Develop structured learning modules for vocabulary, grammar, reading, and comprehension.

### 4. Interactive Assessment

Add quizzes, tests, and performance tracking.

### 5. Personalized Learning

Introduce user accounts, learning history, levels, achievements, and progress dashboards.

### 6. Visual Learning

Include illustrations, visual explanations, and educational resources to make Sanskrit literature easier to understand.

### 7. Retrieval and Generation Improvements

Improve chapter summarization, evidence coverage, reference validation, and answer evaluation.

---

## 🔐 Data and Security Notes

- Do not upload virtual environments or downloaded model weights.
- Do not commit API keys, access tokens, passwords, or private configuration files.
- Check the license and redistribution permissions of literature datasets and translations.
- Avoid committing large generated embedding files unless necessary.
- Use environment variables for sensitive configuration.
- Keep user-specific and local database files out of version control.

---

## 👨‍💻 Developer

**Shiv Pramod Koli**

B.E. Information Technology  
Bharati Vidyapeeth College of Engineering, Navi Mumbai

GitHub: [@shivkoli07](https://github.com/shivkoli07)

Project Repository: [Sanskrit-RAG_LLM_Model-Project](https://github.com/shivkoli07/Sanskrit-RAG_LLM_Model-Project)

---

## 📜 Project Status

**Granthasetu is currently under active development.**

The multilingual Bhagavad Gita data-processing and retrieval pipeline, local LLM generation, and FastAPI backend have been implemented. Frontend development and further improvements to chapter-level summarization, multilingual evaluation, and learning features are ongoing.

---

## 🙏 Acknowledgements

This project builds upon open-source NLP, embedding, and language-model technologies, including Sentence Transformers, Hugging Face, Ollama, Qwen, and FastAPI.

We acknowledge the creators and translators of the Sanskrit literature resources used in the project, subject to their respective licensing and attribution requirements.

---

<p align="center">
  <strong>🕉️ Granthasetu – Connecting Ancient Wisdom with Modern AI</strong>
</p>
