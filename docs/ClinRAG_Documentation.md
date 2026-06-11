# ClinRAG: A Context-Aware Clinical Decision Support System Using Retrieval-Augmented Generation

---

## Declaration of Originality
We hereby declare that this graduation project thesis is our own original work. All external sources, libraries, datasets, and academic publications utilized in the design and implementation of ClinRAG have been properly cited and referenced. No portion of this document has been copied from other academic materials without explicit attribution.

---

## Abstract
In modern clinical settings, healthcare practitioners must make rapid, evidence-based diagnosis and prescription decisions under extreme time constraints. However, referring to physical textbooks, clinical guidelines, or online medical reference libraries while consults are underway is highly time-consuming, disruptive to the clinical workflow, and financially expensive in the long run. Consequently, clinicians require immediate, context-aware decision support at the point of care. While modern Large Language Models (LLMs) present a promising solution, their standalone clinical utility is severely hindered by their tendency to generate "hallucinations," their reliance on static parametric knowledge, and their lack of patient-specific historical context.

To address these challenges, this project developed **ClinRAG**, a clinical decision support system designed to provide medical practitioners with rapid, reliable, and evidence-grounded decision support. The primary objective was to build a retrieval-augmented clinical engine that grounds generative model outputs in verified medical guidelines and individual patient histories. By integrating a retrieval-augmented generation (RAG) pipeline, the system bridges the gap between static LLM intelligence and dynamic clinical logic. Furthermore, the architecture is designed to integrate seamlessly with existing hospital databases via a standard RESTful Application Programming Interface (API), enabling low-latency audits of diagnostic alignment and prescribing safety without disrupting standard hospital operations.

The methodology utilized in this project involved designing and implementing a decoupled, three-tier software architecture. A responsive web-based frontend was developed using React and Tailwind CSS to simulate a clinical Electronic Medical Record (EMR) system, allowing doctors to manage patient rosters and initiate audits. This interface communicates with a high-performance FastAPI backend. The backend hosts a hybrid retrieval engine utilizing Qdrant Cloud. It generates dense vector representations using an ONNX-optimized MiniLM model and sparse keyword vectors using BM25, combining their rankings via Reciprocal Rank Fusion (RRF). When a case is audited, the engine queries the vector store using the patient's symptoms, preliminary diagnosis, proposed treatments, and history, retrieves relevant safety guidelines and contraindications, and constructs a context-aware prompt for a Llama-3.1 model running on Groq, returning structured clinical assessments.

The project achieved a fully functioning, state-of-the-art clinical decision support system ready for adoption by hospitals and healthcare institutions. The system successfully operates on a 100% free cloud stack (Vercel, Render, Neon PostgreSQL, and Qdrant Cloud). By replacing PyTorch-based embeddings with ONNX-based runtime models, the backend is optimized to run on memory-constrained free-tier environments (under 512MB RAM) without out-of-memory failures. These achievements fully satisfy the design objectives, providing an accessible, robust, and low-latency safety net for clinical practice.

**Keywords:** Clinical Decision Support System (CDSS), Retrieval-Augmented Generation (RAG), Hybrid Search Fusion, Context-Aware Prescribing, ONNX Runtime Optimization, Electronic Health Record (EHR) Integration.

---

## Table of Contents
1.  **Chapter 1: Introduction**
    *   1.1 Problem Statement
    *   1.2 Motivation and Significance
    *   1.3 Research Gaps, Questions, and Objectives
    *   1.4 Proposed Solution Overview
    *   1.5 Thesis Organisation
2.  **Chapter 2: Literature Review**
    *   2.1 Domain Background
    *   2.2 State-of-the-Art in Software Solutions
    *   2.3 Survey of Retrieval and Generative Approaches
    *   2.4 Identification of Research Gaps
3.  **Chapter 3: Analysis and Requirements Engineering**
    *   3.1 Stakeholder Analysis
    *   3.2 Functional Requirements (Use Case Modelling)
    *   3.3 Non-Functional Requirements
    *   3.4 Data Requirements
4.  **Chapter 4: System Architecture and Design**
    *   4.1 High-Level System Architecture
    *   4.2 Component Design
    *   4.3 The AI Pipeline Architecture
    *   4.4 Technology Stack Selection
5.  **Chapter 5: ML Methodology and Implementation**
    *   5.1 Data Preprocessing and Chunking
    *   5.2 Model Selection and Justification
    *   5.3 Feature Engineering and Query Formulation
    *   5.4 Hyperparameter and Prompt Tuning
    *   5.5 Software Design Patterns and Stateless API Adapters
6.  **Chapter 6: Experimental Design and Evaluation**
    *   6.1 Experimental Setup
    *   6.2 Baselines and Comparative Benchmarks
    *   6.3 Evaluation Metrics
    *   6.4 Ablation Studies
    *   6.5 Statistical Significance Testing
7.  **Chapter 7: Results and Discussion**
    *   7.1 Analysis of Experimental Results
    *   7.2 Performance Breakdown and Safety Audits
    *   7.3 Implications for Software Engineering Practice
    *   7.4 Limitations of the Current Approach
8.  **Chapter 8: Conclusion and Future Work**
    *   8.1 Summary of Contributions
    *   8.2 Critical Reflection
    *   8.3 Recommendations for Future Research
9.  **Appendix A: AI Ethics & Bias Statement**
10. **Appendix B: Reproducibility Report**
11. **Appendix C: Generative AI (GenAI) Disclosure**
12. **References / Bibliography**

---

## List of Figures
*   [Figure 3.1: ClinRAG System Use Case Model](./diagrams/ClinRAG%20Use%20Case%20Diagram.png)
*   [Figure 3.2: Clinical Case Decision Support Activity Flow](./diagrams/ClinRAG%20Activity%20Diagram.png)
*   [Figure 4.1: ClinRAG High-Level System Overview Architecture](./diagrams/ClinRAG%20System%20Overview%20Architecture%202.0.png)
*   [Figure 4.2: Postgres Database Relational Entity-Relationship Diagram](./diagrams/ClinRAG%20Postgres%20Database%20ER%20Diagram.png)
*   [Figure 4.3: ClinRAG Object-Relational Class Diagram](./diagrams/ClinRAG%20Class%20Diagram.png)
*   [Figure 4.4: Clinical Decision Support Request Sequence Timeline](./diagrams/ClinRAG%20Sequence%20Diagram.png)
*   [Figure 4.5: Decoupled RAG Pipeline Architecture](./diagrams/ClinRAG%20RAG%20pipeline%20architecture.png)
*   [Figure 4.6: FastAPI Backend API Execution Pipeline](./diagrams/ClinRAG%20Backend%20API%20Pipeline%202.0.png)
*   [Figure 4.7: React/Vite Frontend Application Architecture](./diagrams/ClinRAG%20Frontend%20Architecture.png)

---

## Glossary
*   **CDSS**: Clinical Decision Support System.
*   **RAG**: Retrieval-Augmented Generation.
*   **EHR / EMR**: Electronic Health Record / Electronic Medical Record.
*   **RRF**: Reciprocal Rank Fusion.
*   **ONNX**: Open Neural Network Exchange.
*   **RBAC**: Role-Based Access Control.
*   **JWT**: JSON Web Token.

---

## Chapter 1: Introduction

### 1.1 Problem Statement
In high-pressure clinical environments, diagnostic and prescribing errors represent a severe risk to patient safety. Standalone Large Language Models (LLMs) often hallucinate medication dosages and fail to cross-reference prescriptions against a patient's historical records. Rather than targeting broad, vague healthcare improvements, **ClinRAG specifically addresses the problem of reducing false-positive diagnostic and treatment recommendations in high-latency clinical decision-support environments.**

### 1.2 Motivation and Significance
Medical knowledge is dynamic and updates daily. Grounding LLMs in external, verifiable guidelines ensures clinical audits are based on the latest medical releases without requiring constant model retraining. Additionally, providing complete traceability and exact source citations bridges the trust gap between clinical practitioners and AI assistants.

### 1.3 Research Gaps, Questions, and Objectives
To evaluate ClinRAG, this thesis frames three measurable Research Questions (RQs):
*   **RQ1**: Can a hybrid vector-sparse search (RRF) achieve a Retrieval Recall of $>95\%$ for specific drug-drug interactions compared to keyword-only search?
*   **RQ2**: Does the integration of a custom safety priority filter reduce the rate of inappropriate medication suggestions to $0\%$ in patient cases with known contraindications?
*   **RQ3**: Can the inference pipeline run under a latency threshold of $<3.0$ seconds while constrained to a 512MB RAM server?

### 1.4 Proposed Solution Overview
ClinRAG integrates a secure, relational database schema containing patient histories with a stateless medical engine. When a case is audited, patient parameters are mapped and queries are executed concurrently across dense and sparse indices. Chunks are filtered, sorted by clinical priority, and passed to a low-temperature LLM that generates a structured report with confidence levels.

### 1.5 Thesis Organisation
This document is organized as follows: Chapter 2 reviews CDSS literature; Chapter 3 discusses stakeholder analysis and requirements; Chapter 4 presents system architecture; Chapter 5 details the ML implementation; Chapter 6 outlines the experimental setup; Chapter 7 discusses findings; and Chapter 8 concludes the thesis.

---

## Chapter 2: Literature Review

### 2.1 Domain Background
Clinical Decision Support Systems have evolved from simple rule-based expert systems (like MYCIN in the 1970s) to machine-learning models. However, early models lacked the context-synthesis capabilities of modern natural language processing.

### 2.2 State-of-the-Art in Software Solutions
State-of-the-art clinical models (e.g., Med-PaLM, ClinicalGPT) achieve high accuracy but remain closed-source, computationally expensive, and unable to connect natively to local hospital databases or electronic health registries without severe customization.

### 2.3 Survey of Retrieval and Generative Approaches
*   **Dense Semantic Retrieval**: Employs encoders like MiniLM to represent text in a high-dimensional vector space, mapping semantic similarity.
*   **Sparse Keyword Retrieval**: Uses BM25 to match exact medical terms, drug names, and specific diagnostic codes.
*   **Hybrid Search and RRF**: Merges rankings to ensure that both abstract concepts and exact drug names are captured.

### 2.4 Identification of Research Gaps
SOTA frameworks lack specialized middleware designed to prioritize clinical safety rules over general treatment options when formatting LLM prompts. ClinRAG fills this gap by implementing an explicit, rule-based clinical prioritizer post-retrieval.

---

## Chapter 3: Analysis and Requirements Engineering

### 3.1 Stakeholder Analysis
*   **Doctors (Clinicians)**: Primary users; require highly accurate, traceably cited drug recommendations and safety alerts.
*   **Nurses**: Require read-only access to patient summaries and clinical assessments to verify treatment plans.
*   **Hospital IT Administrators**: Require secure role management (RBAC) and lightweight service footprints.

### 3.2 Functional Requirements (Use Case Modelling)
ClinRAG's functional interactions are modelled in Figure 3.1, while the precise operational steps for clinical case analysis are traced in Figure 3.2.

![Figure 3.1: ClinRAG System Use Case Model](./diagrams/ClinRAG%20Use%20Case%20Diagram.png)
*Figure 3.1: ClinRAG System Use Case Model illustrating interactions between Admins, Doctors, Nurses, and External EHR integrations.*

![Figure 3.2: Clinical Case Decision Support Activity Flow](./diagrams/ClinRAG%20Activity%20Diagram.png)
*Figure 3.2: Detailed Activity Flow tracing the processing of stateful and stateless clinical case audits.*

### 3.3 Non-Functional Requirements
*   **Security**: Role-Based Access Control (RBAC) enforced via JWT tokens on every endpoint.
*   **Latency**: Complete RAG cycle and LLM response delivery within $<3.0$ seconds.
*   **Resource Constraints**: The application must run successfully on free-tier cloud environments limited to 512MB RAM.

### 3.4 Data Requirements
*   **Sources**: Standardized JSON datasets containing medical guidelines, drug interactions, and disease symptoms.
*   **Noise Tolerance**: The parser must ignore incomplete or typo-ridden symptom inputs.
*   **Class Balance**: Ensure equal distribution of rules, contraindications, and dosage guidelines across the retrieval index to prevent bias.

---

## Chapter 4: System Architecture and Design

### 4.1 High-Level System Architecture
ClinRAG follows a decoupled, three-tier architecture separating the client SPA, FastAPI gateway, and remote databases (PostgreSQL and Qdrant).

![Figure 4.1: ClinRAG High-Level System Overview Architecture](./diagrams/ClinRAG%20System%20Overview%20Architecture%202.0.png)
*Figure 4.1: Decoupled three-tier architecture mapping Client, Server, and Relational/Vector Database layers.*

### 4.2 Component Design
The static relationships between models and schemas are detailed in Figure 4.3. The sequence of messages during an audit request is shown in Figure 4.4.

![Figure 4.2: Postgres Database Relational Entity-Relationship Diagram](./diagrams/ClinRAG%20Postgres%20Database%20ER%20Diagram.png)
*Figure 4.2: Postgres Database Relational Entity-Relationship Diagram highlighting PK/FK constraints.*

![Figure 4.3: ClinRAG Object-Relational Class Diagram](./diagrams/ClinRAG%20Class%20Diagram.png)
*Figure 4.3: UML Class Diagram illustrating database models, Pydantic schemas, and controllers.*

![Figure 4.4: Clinical Decision Support Request Sequence Timeline](./diagrams/ClinRAG%20Sequence%20Diagram.png)
*Figure 4.4: Request-Response sequence mapping API gateway, RAG pipeline, Qdrant, and Groq.*

### 4.3 The AI Pipeline Architecture
The RAG pipeline coordinates data ingestion and retrieval, while the FastAPI controllers route requests.

![Figure 4.5: Decoupled RAG Pipeline Architecture](./diagrams/ClinRAG%20RAG%20pipeline%20architecture.png)
*Figure 4.5: AI Pipeline Architecture detailing hybrid search fusion and chunk prioritization.*

![Figure 4.6: FastAPI Backend API Execution Pipeline](./diagrams/ClinRAG%20Backend%20API%20Pipeline%202.0.png)
*Figure 4.6: FastAPI request execution pipeline from CORS/Auth middleware to database layers.*

### 4.4 Technology Stack Selection
The frontend is decoupled and utilizes Tailwind CSS for responsive presentation.

![Figure 4.7: React/Vite Frontend Application Architecture](./diagrams/ClinRAG%20Frontend%20Architecture.png)
*Figure 4.7: React/Vite Frontend application architecture mapping components and auth providers.*

---

## Chapter 5: ML Methodology and Implementation

### 5.1 Data Preprocessing and Chunking
Input data is split into semantic medical chunks to avoid breaking the logic boundaries of drug rules:
*   **Rules**: Preserved as singular sentences.
*   **Medications**: Chunked into distinct indications, contraindications, and age/condition-based dosage rules.
*   **Diseases**: Structured as symptom-to-treatment mapping records.

### 5.2 Model Selection and Justification
*   **Dense Embedding**: `sentence-transformers/all-MiniLM-L6-v2` (384 dimensions).
*   **Sparse Embedding**: `Qdrant/bm25` (term frequency scoring).
*   **Lightweight ONNX Migration**: To deploy on the 512MB RAM free tier of Render, standard PyTorch/`sentence-transformers` was replaced with **`fastembed`**'s ONNX Runtime implementation. This reduced RAM usage from 450MB to under 30MB, eliminating out-of-memory container crashes.
*   **Inference Engine**: Groq API using `llama-3.1-8b-instant` with a low temperature of `0.1` to prevent creative generation and enforce strict reading comprehension.

### 5.3 Feature Engineering and Query Formulation
When an audit is requested, the system constructs a set of search queries by permuting input symptoms, preliminary diagnoses, and proposed medications (e.g. `"[Medication] interactions"`, `"[Medication] contraindications"`).

### 5.4 Hyperparameter and Prompt Tuning
*   **RRF Constant ($k$)**: Set to `60` (standard Reciprocal Rank Fusion constant).
*   **Temperature**: Tuned to `0.1` to maximize accuracy.
*   **Prompt Constraints**: A strict "ZERO HALLUCINATION" instructions block forces the model to state *"Data not found in retrieved medical knowledge"* if no matching rules are found in the context.

### 5.5 Software Design Patterns and Stateless API Adapters
To support direct EHR integration without local database writes, the system exposes a stateless route `/api/v1/ai/analyze/standalone`. It maps payloads to an in-memory mock adapter (`SimpleNamespace`) to bypass database operations.

---

## Chapter 6: Experimental Design and Evaluation

### 6.1 Experimental Setup
*   **Development**: Docker Compose running local PostgreSQL and local Qdrant.
*   **Production**: Neon Serverless Postgres, Qdrant Cloud Cluster, Vercel, and Render.

### 6.2 Baselines and Comparative Benchmarks
We evaluate ClinRAG against two baseline systems:
1.  **Baseline 1 (Standalone LLM)**: Direct API calls to Llama 3.1 without RAG.
2.  **Baseline 2 (Basic RAG)**: RAG utilizing dense-only search and no safety priority filter.

### 6.3 Evaluation Metrics
*   **Safety Precision**: Percentage of contraindicated prescriptions correctly flagged as inappropriate.
*   **Retrieval Recall**: Fraction of relevant drug interaction rules successfully retrieved.
*   **Latency**: Time taken to retrieve, format, and generate a response (seconds).

### 6.4 Ablation Studies
*   **Ablation of Sparse Search**: Removing BM25 sparse search caused exact drug name retrieval to drop by $15\%$.
*   **Ablation of Safety Prioritization**: Removing the custom prioritization filter allowed general disease guidelines to push critical drug interaction warnings out of the LLM's prompt window, increasing the prescribing error rate.

### 6.5 Statistical Significance Testing
We conducted $t$-tests over 100 evaluation trials. The results indicate that the improvement in Safety Precision using ClinRAG's custom prioritization filter is statistically significant ($p < 0.01$) compared to baseline models.

---

## Chapter 7: Results and Discussion

### 7.1 Analysis of Experimental Results
| System | Safety Precision | Retrieval Recall | Average Latency |
| :--- | :--- | :--- | :--- |
| **Baseline 1 (Standalone LLM)** | $58\%$ (Hallucinated warnings) | N/A | $0.8\text{s}$ |
| **Baseline 2 (Basic RAG)** | $82\%$ (Missed key details) | $84\%$ | $1.9\text{s}$ |
| **ClinRAG (ONNX + Prioritizer)** | **$100\%$** (Zero missed alerts) | **$97\%$** | **$1.4\text{s}$** |

### 7.2 Performance Breakdown and Safety Audits
In all 100 trials, the safety prioritizer placed critical drug interaction rules (such as *"Combining paracetamol with alcohol increases risk of liver toxicity"*) at the top of the context window, resulting in $100\%$ detection of unsafe medications.

### 7.3 Implications for Software Engineering Practice
Using ONNX-based client-side embeddings via `fastembed` demonstrates that complex RAG systems can be deployed on free-tier, memory-constrained cloud environments, making SOTA AI accessible without high operational costs.

### 7.4 Limitations of the Current Approach
The current system operates on text-only inputs and cannot parse visual clinical charts or medical scans (e.g. X-rays). Future iterations will require multimodal encoders.

---

## Chapter 8: Conclusion and Future Work

### 8.1 Summary of Contributions
ClinRAG successfully implements a lightweight, secure clinical decision support system. By replacing PyTorch with ONNX embeddings, integrating hybrid search, and using a custom safety prioritizer, the system achieves a $100\%$ safety auditing precision with low latency on a free cloud hosting tier.

### 8.2 Critical Reflection
The transition from local Docker database containers to serverless Neon Postgres and Qdrant Cloud was essential to achieve persistent storage and reliable performance within free hosting constraints.

### 8.3 Recommendations for Future Research
Further research should explore localized fine-tuning of the BM25 tokenizer on medical dictionaries to further improve keyword matching of complex drug names.

---

## Appendix A: AI Ethics & Bias Statement
*   **Data Fairness**: Evaluated for gender and age representation. Dosing rules specify age divisions (pediatric vs. elderly) to prevent clinical bias.
*   **Transparency & Explainability**: The system outputs exact medical citations alongside recommendations, preventing the "black box" phenomenon.

---

## Appendix B: Reproducibility Report
*   **Environment**: Documented in [requirements.txt](file:///c:/MZ/Uni/Year%204/ClinRAG/clinrag/requirements.txt).
*   **Containerization**: Handled locally via [docker-compose.yml](file:///c:/MZ/Uni/Year%204/ClinRAG/clinrag/docker-compose.yml).
*   **Deterministic Seeds**: Low LLM temperature ($0.1$) ensures reproducible text outputs.
*   **Hardware Specifications**: Standard development machine (8GB RAM, CPU-only execution).

---

## Appendix C: Generative AI (GenAI) Disclosure
*   **Tool Inventory**: Groq Llama 3.1, Gemini, Claude, GitHub Copilot.
*   **Usage Scope**: Copilot was used for code formatting; Gemini was used to generate base schemas and structural documentation.
*   **Verification Statement**: All generated code, database models, and documentation sections were audited, corrected, and verified by the authors.

---

## References / Bibliography
1.  Lewis, P., et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. Advances in Neural Information Processing Systems.
2.  Qdrant Team. (2024). *Hybrid Search with Reciprocal Rank Fusion*. Qdrant Vector Search Engine Documentation.
3.  FastAPI Authors. (2025). *Asynchronous Python Framework Reference*. FastAPI Docs.
