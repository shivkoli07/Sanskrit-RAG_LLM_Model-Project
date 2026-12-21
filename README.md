<div align="center">

<!-- ANIMATED HEADER BANNER -->
<img src="https://capsule-render.vercel.app/api?type=venom&color=gradient&customColorList=12,20,24,30&height=260&section=header&text=GRANTHASETU&fontSize=80&fontColor=FFD166&animation=twinkling&fontAlignY=38&desc=%E0%A5%A5%20%E0%A4%B6%E0%A5%8D%E0%A4%B0%E0%A5%80%E0%A4%AE%E0%A4%A6%E0%A5%8D%E0%A4%97%E0%A5%8D%E0%A4%B0%E0%A4%A8%E0%A5%8D%E0%A4%A5%E0%A4%B8%E0%A5%87%E0%A4%A4%E0%A5%81%E0%A4%83%20%E0%A5%A5&descSize=28&descAlignY=62" width="100%" alt="Granthasetu banner"/>

<!-- TYPING EFFECT -->
<a href="https://github.com/shivkoli07">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=22&duration=3200&pause=900&color=FF9933&center=true&vCenter=true&width=820&height=50&lines=%F0%9F%95%89%EF%B8%8F+Bridging+Sanskrit+Literature%2C+Artificial+Intelligence+%26+Digital+Learning;%F0%9F%93%9C+Retrieval-Augmented+Generation+for+Classical+Indian+Literature;%F0%9F%A4%96+Evidence-Grounded+AI+%C2%B7+Local+LLM+%C2%B7+Hybrid+RAG;%F0%9F%8E%93+Sanskrit+Education+%C2%B7+Multilingual+NLP" alt="Typing animation"/>
</a>

<br/>

### ✨ Bridging Sanskrit Literature, Artificial Intelligence & Digital Learning ✨

**A Retrieval-Augmented Generation Framework for Sanskrit Language and Classical Indian Literature**

<br/>

<!-- BADGES ROW 1 -->
<img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
<img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"/>
<img src="https://img.shields.io/badge/Ollama-000000?style=for-the-badge&logo=ollama&logoColor=white" alt="Ollama"/>
<img src="https://img.shields.io/badge/Qwen_2.5_1.5B-6E40C9?style=for-the-badge&logo=alibabacloud&logoColor=white" alt="Qwen"/>
<img src="https://img.shields.io/badge/MongoDB_Atlas-47A248?style=for-the-badge&logo=mongodb&logoColor=white" alt="MongoDB"/>

<!-- BADGES ROW 2 -->
<img src="https://img.shields.io/badge/🤗_Hugging_Face-FFD21E?style=for-the-badge&logoColor=black" alt="Hugging Face"/>
<img src="https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white" alt="NumPy"/>
<img src="https://img.shields.io/badge/Bootstrap-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white" alt="Bootstrap"/>
<img src="https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black" alt="JavaScript"/>
<img src="https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white" alt="Git"/>

<!-- BADGES ROW 3 -->
<img src="https://img.shields.io/badge/Status-In_Development-FF9933?style=flat-square&logo=githubactions&logoColor=white" alt="Status"/>
<img src="https://img.shields.io/badge/Type-Research_%26_Education-138808?style=flat-square" alt="Type"/>
<img src="https://img.shields.io/badge/Inference-100%25_Local-blueviolet?style=flat-square" alt="Local"/>
<img src="https://img.shields.io/badge/Languages-Sanskrit_%7C_English_%7C_Hindi-ff69b4?style=flat-square" alt="Languages"/>
<img src="https://img.shields.io/badge/Records-5%2C608-success?style=flat-square" alt="Records"/>

<br/><br/>

<p align="center">
  <strong>🛡️ Evidence-Grounded AI · 🌐 Multilingual NLP · 🔍 Hybrid RAG · 🖥️ Local LLM · 📚 Sanskrit Education</strong>
</p>

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=12,20,24,30&height=70&section=header&animation=fadeIn" width="100%" alt="divider"/>

</div>

---

## 🕉️ 1. Overview

> 🌸 **Granthasetu** is an AI-powered Sanskrit literature and language learning platform built around a locally executed Retrieval-Augmented Generation (RAG) architecture.

The project addresses a significant challenge in applying general-purpose Large Language Models to classical Indian literature: models may generate unsupported interpretations, misquote Sanskrit verses, fabricate textual references, or combine explanations from different sources without adequate evidence.

Granthasetu addresses this challenge through a **curated, multilingual, retrieval-grounded architecture** that retrieves relevant passages from structured scripture datasets before generating an answer.

Rather than relying on a standalone LLM's internal knowledge, the system uses a controlled retrieval pipeline, evidence-based prompting, source-reference validation, and confidence-based abstention.

Beyond AI-powered scripture exploration, Granthasetu brings classical literature and Sanskrit education together through interactive scripture readers, a structured Sanskrit learning curriculum, and gamified educational activities.

### 🎯 Core Objectives

- 🔹 Develop a multilingual RAG system for Sanskrit literature.
- 🔹 Enable semantic retrieval across Sanskrit, English, and Hindi.
- 🔹 Generate answers grounded in retrieved scripture passages.
- 🔹 Reduce unsupported generation through evidence validation and controlled abstention.
- 🔹 Preserve original Devanagari text alongside translations.
- 🔹 Provide an interactive environment for reading and learning classical Indian literature.
- 🔹 Make Sanskrit learning accessible through structured lessons and educational games.

<div align="center"><img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%" alt="rainbow line"/></div>

---

## 🏛️ 2. System Architecture

Granthasetu follows a **Local-Data-Grounded Hybrid RAG Architecture** integrated with a full-stack educational platform.

The architecture separates data preparation, retrieval, generation, backend services, and frontend presentation.

### ⚙️ RAG Processing Pipeline

```text
             CURATED SCRIPTURE DATASETS
                         |
                         v
           DATA CLEANING & STANDARDIZATION
                         |
                         v
              MULTILINGUAL NLP PROCESSING
                         |
                         v
              DENSE VECTOR EMBEDDINGS
                         |
                         v
                 HYBRID RETRIEVAL
              /                     \
      Semantic Similarity       Keyword Matching
              \                     /
               \                   /
                v                 v
                  RESULT RANKING
                         |
                         v
                EVIDENCE EXTRACTION
                         |
                         v
             LOCAL LLM (OLLAMA + QWEN)
                         |
                         v
              ANSWER & REFERENCE CHECK
                         |
                +--------+--------+
                |                 |
                v                 v
          GROUNDED ANSWER    CONTROLLED ABSTENTION
                |                 |
                +--------+--------+
                         |
                         v
                  FASTAPI BACKEND
                         |
                         v
                 WEB APPLICATION
```

### 🧭 Architectural Principles

| 🧩 Principle | 🛠️ Implementation |
|---|---|
| 🖥️ Local inference | Ollama with Qwen 2.5 1.5B |
| 📖 Corpus grounding | Responses use retrieved scripture evidence |
| 🌐 Multilingual retrieval | Separate English/Sanskrit and Hindi embedding pipelines |
| 🔍 Hybrid search | 85% semantic similarity and 15% keyword matching |
| ✅ Reference validation | Retrieved chapter and verse references are checked |
| 🚫 Controlled abstention | Unsupported questions are rejected instead of answered speculatively |
| ⚡ Resource optimization | Lightweight local LLM inference for limited hardware |

> 🔐 **Generative API dependency:** The core RAG retrieval and answer-generation pipeline uses a locally hosted model rather than a commercial third-party generative API. The system is designed to keep scripture-based answers grounded in its available datasets.

<div align="center"><img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%" alt="rainbow line"/></div>

---

## 📚 3. Dataset Collection & Preparation

The Bhagavad Gita serves as the primary multilingual corpus for the current RAG implementation.

The collected records were standardized into a consistent JSON structure to support multilingual indexing, metadata filtering, retrieval, and evidence extraction.

### 📖 3.1 Bhagavad Gita Dataset

The corpus contains original Sanskrit verses and their corresponding translations.

| 📦 Dataset component | 🔢 Records |
|---|---:|
| 🕉️ Sanskrit verses | 701 |
| 🇬🇧 English translations | 3,505 |
| 🇮🇳 Hindi translations | 1,402 |
| **🏆 Total searchable records** | **5,608** |

The dataset covers all 18 chapters of the Bhagavad Gita and includes translation records from seven translators.

### 🧹 3.2 Dataset Standardization

Heterogeneous source records were consolidated into a unified structure containing fields such as:

- 🏷️ `chunk_id`
- 🏷️ `chapter`
- 🏷️ `verse`
- 🏷️ `language`
- 🏷️ `translator`
- 🏷️ `content`
- 🏷️ `metadata`

The preparation process includes:

1. Collection of Sanskrit verses and translated records.
2. UTF-8 and Devanagari text integrity verification.
3. Translation attribution preservation.
4. Standardization of chapter and verse identifiers.
5. Record validation and duplicate checks.
6. Creation of retrieval-ready documents and chunks.
7. Separation of language-specific records for embedding generation.

The processed corpus is stored in structured JSON files for reproducible retrieval.

### ⚔️ 3.3 Mahabharata Dataset Preparation

The project also includes a Mahabharata data preparation workflow.

Using `merge_mahabharata.py`, approximately **11,721 parallel Sanskrit–English verse pairs** were aligned across the epic's 18 Parvas.

This creates a structured foundation for multilingual Mahabharata exploration and future expansion of the retrieval corpus.

The Mahabharata preparation dataset is maintained separately from the primary 5,608-record Bhagavad Gita retrieval index.

### 📜 3.4 Additional Literature

The platform includes dedicated literature sections for:

- 🪔 **Bhagavad Gita (श्रीमद्भगवद्गीता)**
- 🏹 **Valmiki Ramayana (श्रीमद्वाल्मीकिरामायणम्)**
- ⚔️ **Mahabharata (महाभारतम्)**

These sections provide a foundation for integrated scripture reading and future expansion of corpus-grounded AI assistance.

<div align="center"><img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%" alt="rainbow line"/></div>

---

## 🧠 4. Multilingual NLP & Semantic Embeddings

A central engineering objective was to support conceptual search rather than relying exclusively on exact keyword matching.

For example, a user searching for "selfless action" should be able to retrieve relevant Bhagavad Gita passages even when the original verse uses different terminology.

To support this, Granthasetu uses two specialized sentence-transformer models.

### 🔮 4.1 Embedding Models

| 🌍 Language group | 🤖 Model | 📐 Vector dimensions | 🔢 Records |
|---|---|---:|---:|
| English and Sanskrit | `Bheri/ithasa-labse-en-sa` | 768 | 4,206 |
| Hindi | `sentence-transformers/LaBSE` | 768 | 1,402 |

The generated embedding matrices are normalized and stored in NumPy `.npz` files.

### ❓ 4.2 Why Separate Embedding Pipelines?

Sanskrit, English, and Hindi have different linguistic characteristics and representation requirements.

The implementation therefore maintains:

- ✔️ A unified English/Sanskrit embedding index.
- ✔️ A separate Hindi embedding index.
- ✔️ Language-aware record selection.
- ✔️ Consistent metadata association between embeddings and scripture records.

This avoids mixing incompatible embedding records during retrieval.

### 🎯 4.3 Semantic Retrieval

The user's query is transformed into an embedding using the corresponding language model.

Cosine similarity is then used to identify semantically related passages.

This allows the system to retrieve relevant scripture content even when the query wording differs from the original verse or translation.

<div align="center"><img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%" alt="rainbow line"/></div>

---

## 🔍 5. Hybrid Retrieval Engine

📂 **Implementation:** `scripts/unified_multilingual_search.py`

The retrieval engine combines dense semantic similarity with lexical keyword matching.

### 📊 5.1 Hybrid Scoring

The implemented scoring configuration is:

$$
S(q,d)=0.85S_{\text{semantic}}+0.15S_{\text{keyword}}
$$

Where:

- 🔸 $S(q,d)$ represents the combined relevance score.
- 🔸 $S_{\text{semantic}}$ represents dense semantic similarity.
- 🔸 $S_{\text{keyword}}$ represents lexical keyword matching.

The semantic component identifies conceptually related passages, while keyword matching provides additional relevance signals.

### 🌱 5.2 Query Expansion

Initial experiments revealed that conceptually related queries could rank relevant passages below less useful results.

To address this, domain-specific query expansion was introduced for four concepts:

| 💡 Concept | 🎯 Retrieval objective |
|---|---|
| 🧘 Karma Yoga | Identify passages concerning the path of selfless action |
| 🤲 Selfless action | Retrieve verses about action without selfish motivation |
| 🍃 Detachment from results | Identify teachings concerning attachment to outcomes |
| ⚖️ Duty and action | Retrieve passages concerning responsibility and prescribed action |

The expansion process enriches the original query with related terminology before retrieval.

### 🚀 5.3 Retrieval Optimizations

The retrieval engine also incorporates:

- ⚡ Exact chapter and verse reference parsing.
- ⚡ Chapter-specific filtering.
- ⚡ Language-aware retrieval.
- ⚡ Duplicate-result removal.
- ⚡ Top-K result selection.
- ⚡ Concept-based ranking improvements.
- ⚡ Metadata-based evidence selection.

The current configuration retrieves up to five passages for conceptual queries and up to eight passages for chapter-level summaries.

<div align="center"><img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%" alt="rainbow line"/></div>

---

## 🤖 6. Local LLM Generation & Evidence Grounding

📂 **Implementation:** `scripts/rag_generation.py`

Granthasetu uses a locally hosted Large Language Model to generate natural-language explanations from retrieved scripture evidence.

### 🎛️ Model Configuration

| ⚙️ Parameter | 🔧 Configuration |
|---|---|
| Runtime | Ollama |
| Model | `qwen2.5:1.5b` |
| Context window | 4,096 tokens |
| Maximum output | 750 tokens |
| Temperature | 0.1 |
| Retrieval threshold | 0.30 |
| Generation mode | Evidence-grounded |

### 🔄 6.1 Generation Workflow

The generation module separates answer preparation into distinct stages.

**1️⃣ Evidence preparation**

`prepare_evidence()` organizes retrieved scripture passages and their associated metadata.

**2️⃣ Prompt construction**

`build_prompt()` creates a structured prompt instructing the model to answer using the supplied evidence rather than unsupported external knowledge.

**3️⃣ Local inference**

`generate_with_ollama()` sends the prompt to the locally hosted Ollama generation endpoint.

**4️⃣ Reference validation**

The generated response is checked against the available retrieved references.

**5️⃣ Controlled abstention**

When retrieval confidence is insufficient, the system returns an insufficient-evidence response instead of generating an unsupported answer.

Example abstention:

> ⚠️ I could not find sufficient supporting information in the available Bhagavad Gita dataset.

### 🏠 6.2 Why Local Generation?

Running the model locally provides:

- 🟢 Reduced dependence on commercial generative APIs.
- 🟢 Greater control over the generation pipeline.
- 🟢 No requirement to transmit scripture queries to an external LLM provider.
- 🟢 Reproducible model configuration.
- 🟢 Better control over evidence-grounded prompting.

The implementation was optimized for a resource-constrained Windows workstation using CPU-based inference.

<div align="center"><img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%" alt="rainbow line"/></div>

---

## 🔌 7. Backend Architecture

📂 **Implementation:** `backend/main.py`

The backend is developed using FastAPI and Uvicorn.

It exposes the retrieval and generation pipeline through HTTP endpoints and connects the frontend with the locally running RAG system.

### 🌐 API Endpoints

| 📡 Method | 🔗 Endpoint | 🎯 Purpose |
|---|---|---|
| ![GET](https://img.shields.io/badge/GET-61AFFE?style=flat-square) | `/` | API availability |
| ![GET](https://img.shields.io/badge/GET-61AFFE?style=flat-square) | `/health` | Backend health check |
| ![POST](https://img.shields.io/badge/POST-49CC90?style=flat-square) | `/ask` | Submit a question to the RAG pipeline |

### 📨 Request Structure

```json
{
  "question": "What is Karma Yoga?",
  "language": "English"
}
```

### 🧾 Backend Responsibilities

- 🔹 Request validation using Pydantic.
- 🔹 Question and language handling.
- 🔹 Integration with the RAG retrieval module.
- 🔹 Local LLM generation.
- 🔹 Reference and response handling.
- 🔹 Structured API responses.
- 🔹 Cross-Origin Resource Sharing configuration.

CORS is configured to support the frontend development environments running on ports 5500 and 5173.

<div align="center"><img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%" alt="rainbow line"/></div>

---

## 🎓 8. Granthasetu Learning Platform

Granthasetu extends beyond a conventional scripture question-answering system.

It combines AI-powered literature exploration with an interactive educational experience.

### 💬 8.1 AI Assistant

An AI-powered interface for asking questions about the Bhagavad Gita.

Key capabilities:

- ✨ Natural-language questions.
- ✨ English, Hindi, and Sanskrit retrieval support.
- ✨ Conceptual scripture search.
- ✨ Chapter and verse-specific queries.
- ✨ Evidence-grounded explanations.
- ✨ Retrieved scripture references.
- ✨ Insufficient-evidence responses.

### 🏛️ 8.2 Sacred Literature Library

An organized reading environment for exploring classical Indian scriptures.

**🪔 Bhagavad Gita — श्रीमद्भगवद्गीता**

Explore the dialogue between Shri Krishna and Arjuna, including teachings on Karma Yoga, Bhakti Yoga, Jnana Yoga, and Dharma.

**🏹 Ramayana — श्रीमद्वाल्मीकिरामायणम्**

Explore the epic of Maharshi Valmiki, covering the life, ideals, and journey of Shri Rama across seven Kandas.

**⚔️ Mahabharata — महाभारतम्**

Explore the monumental epic attributed to Maharshi Vedavyasa, covering ethics, statecraft, human responsibilities, and the Kurukshetra narrative across eighteen Parvas.

### 🧑‍🏫 8.3 Interactive Sanskrit Tutor

A structured, eight-phase Sanskrit learning curriculum designed for beginners.

The learning framework covers:

- 🔤 Devanagari Varnamala.
- 📝 Sanskrit vocabulary.
- 🌿 Dhatu (verb roots).
- 📐 Vibhakti (noun declensions).
- 🔗 Sandhi rules.
- 📘 Grammar fundamentals.
- 📖 Reading and comprehension.
- 🏅 Practice and assessment.

The tutor is designed to support progressive learning through lessons, exercises, and learner progress tracking.

### 🎮 8.4 Gamified Sanskrit Learning

The educational games section makes Sanskrit practice more engaging through interactive activities.

Learning activities include:

- 🧩 Sandhi word puzzles.
- 🗂️ Sanskrit vocabulary exercises.
- 📜 Scripture-based questions.
- 🗣️ Famous dialogue identification.
- 🌼 Subhashita-related exercises.
- 🏆 XP and achievement-based progression.

### 🏅 8.5 Learner Progress & Certification

The learning platform integrates MongoDB Atlas for tutor progress persistence.

**🗄️ Database integration:**

- 🍃 Database: `granthasetu_db`
- 🍃 Collection: `tutor_progress`
- 🍃 Backend modules: `backend/database.py` and `backend/tutor_routes.py`
- 🍃 Database access: asynchronous PyMongo integration.

The planned certification workflow supports learner achievements and completion certificates with unique identifiers in the format:

`GS-SKT-2026-XXXXXX`

Certificate generation is designed to support print-ready PDF output.

<div align="center"><img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%" alt="rainbow line"/></div>

---

## 📈 9. Experimental Evaluation & Results

The RAG pipeline was evaluated using exact-reference retrieval, conceptual queries, chapter filtering, and out-of-domain questions.

### 🧪 9.1 Retrieval Benchmarks

| 🔬 Evaluation | ❓ Query / Test | ✅ Observed result |
|---|---|---|
| 🎯 Exact verse retrieval | Bhagavad Gita 2.47 | Correct verse ranked first; score 0.9680 |
| 💡 Conceptual retrieval | Importance of selfless action | BG 18.23 improved from Rank 3 to Rank 1 after query expansion; score 0.5833 |
| 📑 Chapter filtering | Summarize Chapter 2 | Eight retrieved passages restricted to Chapter 2 |
| 🧘 Karma Yoga | Explain Karma Yoga | Relevant passages including BG 2.47, 2.48, 3.8, and 3.19 |
| 🍃 Detachment | Detachment from fruits of action | Relevant passages including BG 5.12, 2.47, and 4.20 |

### 🤖 9.2 Generation Evaluation

A six-query English evaluation suite was conducted.

| 📏 Metric | 📊 Observed result |
|---|---:|
| Total benchmark queries | 6 |
| In-domain queries | 4 |
| Out-of-domain queries | 2 |
| ✅ Grounded answers generated | 4 |
| 🚫 Unsupported queries correctly abstained | 2 |
| ❌ Execution errors | 0 |

> 🏁 **Evaluation outcome:** All six test cases completed without execution errors, with four grounded answers and two controlled abstentions.

These results represent the observed outcomes of the tested evaluation suite, not a guarantee of universal factual accuracy.

### 🔭 9.3 Evaluation Scope

The current evaluation focuses on retrieval relevance, reference handling, chapter filtering, and controlled generation.

Further evaluation is required for:

- 🔶 Larger benchmark datasets.
- 🔶 Sanskrit linguistic accuracy.
- 🔶 Translation consistency.
- 🔶 Answer faithfulness.
- 🔶 Citation precision and recall.
- 🔶 Cross-chapter conceptual reasoning.
- 🔶 Performance across different hardware configurations.

<div align="center"><img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%" alt="rainbow line"/></div>

---

## 🛠️ 10. Engineering Challenges & Solutions

| 🚧 Engineering challenge | 💡 Implemented solution |
|---|---|
| Inconsistent source structures | Unified multilingual JSON schema and metadata standardization |
| Devanagari text integrity | UTF-8 verification and structured text processing |
| Conceptual queries missing relevant verses | Hybrid retrieval with domain-specific query expansion |
| Language-specific embedding requirements | Separate English/Sanskrit and Hindi embedding indexes |
| Duplicate or irrelevant retrieval results | Metadata filtering, deduplication, and ranking |
| LLM-generated unsupported explanations | Evidence-based prompting and controlled abstention |
| Limited hardware resources | Lightweight local model through Ollama |
| Browser-to-backend communication | FastAPI CORS configuration |
| Persistent learner progress | MongoDB Atlas integration |

<div align="center"><img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%" alt="rainbow line"/></div>

---

## 💻 11. Technology Stack

### 🧠 Artificial Intelligence & NLP

<img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/NLP-FF6F61?style=flat-square"/>
<img src="https://img.shields.io/badge/RAG-8A2BE2?style=flat-square"/>
<img src="https://img.shields.io/badge/Sentence_Transformers-0A9396?style=flat-square"/>
<img src="https://img.shields.io/badge/Ollama-000000?style=flat-square&logo=ollama&logoColor=white"/>
<img src="https://img.shields.io/badge/Qwen_2.5_1.5B-6E40C9?style=flat-square"/>
<img src="https://img.shields.io/badge/Hugging_Face_Transformers-FFD21E?style=flat-square&logoColor=black"/>

- Python
- Natural Language Processing
- Retrieval-Augmented Generation
- Sentence Transformers
- `Bheri/ithasa-labse-en-sa`
- `sentence-transformers/LaBSE`
- Ollama
- Qwen 2.5 1.5B
- Hugging Face Transformers

### ⚙️ Backend & Data Processing

<img src="https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white"/>
<img src="https://img.shields.io/badge/Uvicorn-499848?style=flat-square"/>
<img src="https://img.shields.io/badge/Pydantic-E92063?style=flat-square&logo=pydantic&logoColor=white"/>
<img src="https://img.shields.io/badge/NumPy-013243?style=flat-square&logo=numpy&logoColor=white"/>
<img src="https://img.shields.io/badge/JSON-000000?style=flat-square&logo=json&logoColor=white"/>
<img src="https://img.shields.io/badge/MongoDB_Atlas-47A248?style=flat-square&logo=mongodb&logoColor=white"/>
<img src="https://img.shields.io/badge/PyMongo-13AA52?style=flat-square"/>

- FastAPI
- Uvicorn
- Pydantic
- NumPy
- JSON-based data processing
- MongoDB Atlas
- PyMongo

### 🎨 Frontend

<img src="https://img.shields.io/badge/HTML5-E34F26?style=flat-square&logo=html5&logoColor=white"/>
<img src="https://img.shields.io/badge/CSS3-1572B6?style=flat-square&logo=css3&logoColor=white"/>
<img src="https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black"/>
<img src="https://img.shields.io/badge/Bootstrap-7952B3?style=flat-square&logo=bootstrap&logoColor=white"/>

- HTML5
- CSS3
- JavaScript
- Bootstrap

### 🧰 Development Tools

<img src="https://img.shields.io/badge/Git-F05032?style=flat-square&logo=git&logoColor=white"/>
<img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white"/>
<img src="https://img.shields.io/badge/VS_Code-007ACC?style=flat-square&logo=visualstudiocode&logoColor=white"/>
<img src="https://img.shields.io/badge/PowerShell-5391FE?style=flat-square&logo=powershell&logoColor=white"/>

- Git
- GitHub
- Visual Studio Code
- PowerShell

<div align="center"><img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%" alt="rainbow line"/></div>

---

## 🗂️ 12. Project Structure

The repository is organized around the RAG pipeline, backend services, frontend application, and data-processing workflows.

```text
Sanskrit-RAG-Project/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   └── tutor_routes.py
│
├── data/
│   ├── raw/
│   ├── processed/
│   │   ├── embeddings/
│   │   ├── nlp/
│   │   ├── preprocessing/
│   │   └── rag/
│   └── reports/
│
├── frontend/
│   ├── assets/
│   ├── data/
│   ├── index.html
│   ├── ai_assistant.html
│   ├── bhagavad_geeta.html
│   ├── ramayana.html
│   ├── mahabharata.html
│   ├── games_section.html
│   └── sanskrit_tutor.html
│
├── frontend-react-backup/
│
├── scripts/
│   ├── unified_multilingual_search.py
│   ├── rag_generation.py
│   ├── verify_merged_dataset.py
│   └── ...
│
├── reports/
├── merge_mahabharata.py
├── .gitignore
└── README.md
```

*The tree illustrates the principal project organization; individual files may vary as development continues.*

<div align="center"><img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%" alt="rainbow line"/></div>

---

## 🏆 13. Research Contributions & Key Highlights

The major engineering contributions of Granthasetu include:

1. 📚 **Multilingual scripture corpus:** Preparation of 5,608 searchable Bhagavad Gita records across Sanskrit, English, and Hindi.
2. 🧬 **Dual embedding architecture:** Separate 768-dimensional embedding pipelines for English/Sanskrit and Hindi.
3. 🔍 **Hybrid retrieval:** Integration of semantic similarity and lexical matching.
4. 💡 **Concept-aware retrieval:** Domain-specific query expansion for philosophical and thematic queries.
5. 🛡️ **Evidence-grounded generation:** Local LLM generation constrained by retrieved scripture passages.
6. 🚫 **Controlled abstention:** Explicit rejection of unsupported questions.
7. 🔌 **Full-stack integration:** Connection of the RAG pipeline to a FastAPI-based web application.
8. 🎓 **Digital Sanskrit education:** Integration of scripture reading, structured learning, gamification, and progress tracking.

<div align="center"><img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%" alt="rainbow line"/></div>

---

## 🔭 14. Current Limitations & Future Scope

Granthasetu is an evolving research and development project.

### ⚠️ Current Limitations

- 🔸 The primary evaluated RAG corpus is currently the Bhagavad Gita.
- 🔸 Mahabharata data preparation is maintained separately from the primary retrieval index.
- 🔸 Ramayana and Mahabharata literature modules require continued corpus integration for equivalent evidence-grounded Q&A.
- 🔸 Chapter-level answer generation requires further refinement for completeness and consistency.
- 🔸 Sanskrit grammar and linguistic analysis require broader evaluation.
- 🔸 Retrieval benchmarks are currently limited in size.

### 🚀 Future Enhancements

- 🌟 Expand multilingual RAG coverage to the Ramayana and Mahabharata.
- 🌟 Improve Sanskrit morphological and grammatical analysis.
- 🌟 Introduce more comprehensive cross-scripture semantic retrieval.
- 🌟 Develop larger human-verified evaluation datasets.
- 🌟 Improve chapter summarization and multi-passage synthesis.
- 🌟 Expand interactive Sanskrit assessments.
- 🌟 Add speech-based learning and pronunciation support.
- 🌟 Improve learner analytics and certification workflows.
- 🌟 Explore more efficient local inference and model optimization.

<div align="center"><img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%" alt="rainbow line"/></div>

---

## ⚖️ 15. Data, Attribution & Research Responsibility

The project uses structured scripture records and translation material collected and processed from source datasets.

Original Sanskrit text, translations, commentaries, and other derived materials may have different copyright and redistribution conditions.

Dataset attribution and applicable licenses should be respected. Public redistribution of third-party translation material must be consistent with the original source's licensing terms.

> 📌 Granthasetu is an educational and research-oriented project. Its AI-generated explanations should be interpreted in the context of the retrieved source passages and should not be treated as a substitute for scholarly editions or expert textual interpretation.

<div align="center"><img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%" alt="rainbow line"/></div>

---

## 🙏 16. Acknowledgements

Granthasetu builds upon the work of the open-source AI and NLP ecosystem, including technologies as:

- 🤗 Hugging Face and Sentence Transformers.
- 🧪 Bheri / Ithasa Lab.
- 🌐 LaBSE.
- 🦙 Ollama.
- 🧠 Qwen.
- ⚡ FastAPI.
- 🍃 MongoDB.
- 🐍 Python scientific computing libraries.

The project acknowledges the researchers, translators, digital archives, and contributors whose work supports the preservation and study of Sanskrit literature.

<div align="center"><img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%" alt="rainbow line"/></div>

---

## 👨‍💻 17. Developer

<div align="center">

**Shiv Pramod Koli**

🎓 B.E. Information Technology  
🏛️ University of Mumbai

<br/>

<a href="https://github.com/shivkoli07"><img src="https://img.shields.io/badge/GitHub-@shivkoli07-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub"/></a>

</div>

---

<div align="center">

<p align="center">
  <strong>🕉️ GRANTHASETU — श्रीमद्ग्रन्थसेतुः 🕉️</strong>
  <br/>
  <em>Bridging Ancient Indian Knowledge with Modern Artificial Intelligence.</em>
  <br/><br/>
  🪔 संस्कृत साहित्यस्य संरक्षणम् । ज्ञानस्य संवर्धनम् । 🪔
</p>

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&size=16&duration=4000&pause=1000&color=138808&center=true&vCenter=true&width=600&height=35&lines=Made+with+%E2%9D%A4%EF%B8%8F+for+Sanskrit+%26+AI;%E0%A4%B8%E0%A4%82%E0%A4%B8%E0%A5%8D%E0%A4%95%E0%A5%83%E0%A4%A4%E0%A4%AE%E0%A5%8D+%E2%9C%A8+Knowledge+%E2%9C%A8+Technology" alt="footer typing"/>

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=12,20,24,30&height=140&section=footer&animation=twinkling" width="100%" alt="footer"/>

</div>
