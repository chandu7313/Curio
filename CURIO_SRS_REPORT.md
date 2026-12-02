# CURIO | SOFTWARE REQUIREMENTS SPECIFICATION

# CURIO
### Universal In-Situ AI Learning Assistant & Knowledge Graph Engine

---

## LOVELY PROFESSIONAL UNIVERSITY
*Transforming Education Transforming India*

### Software Requirements Specification

**COURSE CODE: INT253**

| Name of the students | Registration numbers |
| :--- | :--- |
| [Your Name] | [Your Registration Number] |
| [Partner Name / Optional] | [Partner Reg Number] |
| [Partner Name / Optional] | [Partner Reg Number] |

<br>

**Prepared for**  
**Continuous Assessment 3**

---

\newpage

## Table of Contents

**1. Introduction**
- 1.1 Purpose
- 1.2 Scope
- 1.3 Definitions, Acronyms, and Abbreviations
- 1.4 References
- 1.5 Overview

**2. General Description**
- 2.1 Product Perspective
- 2.2 Product Functions
- 2.3 User Characteristics
- 2.4 General Constraints
- 2.5 Assumptions and Dependencies
- 2.6 Screenshots / Implementation Views

**3. Specific Requirements**
- 3.1 External Interface Requirements
  - 3.1.1 User Interfaces
  - 3.1.2 Hardware Interfaces
  - 3.1.3 Software Interfaces
  - 3.1.4 Communications Interfaces
- 3.2 Functional Requirements
  - 3.2.1 Account Registration and Authentication (FR-AUTH)
  - 3.2.2 In-Situ Document & Selection Workspace (FR-READ)
  - 3.2.3 Real-Time AI Explanation Streaming (FR-STREAM)
  - 3.2.4 Multi-Tier Depth & Code Decomposition (FR-DEPTH)
  - 3.2.5 Knowledge Vault & Collections Management (FR-VAULT)
  - 3.2.6 Knowledge Graph & Semantic Relationships (FR-GRAPH)
  - 3.2.7 Concept Search, Filtering & Discovery (FR-DISC)
  - 3.2.8 Conversational Follow-Up Sessions (FR-CONV)
  - 3.2.9 Learning Analytics & Spaced Repetition (FR-ANALYTICS)
  - 3.2.10 Platform Administration & Moderation (FR-ADMIN)
- 3.5 Non-Functional Requirements
  - 3.5.1 Performance
  - 3.5.2 Reliability
  - 3.5.3 Availability
  - 3.5.4 Security
  - 3.5.5 Maintainability
  - 3.5.6 Portability
- 3.7 Design Constraints
- 3.9 Other Requirements

**4. Analysis Models**
- 4.1 Data Flow Diagrams (DFD)
  - 4.1.1 Context-Level DFD (Level 0)
  - 4.1.2 Level 1 DFD — Major Processes
  - 4.1.3 Data Store Descriptions
  - 4.1.4 Representative User Flow — Highlight, Stream & Save Concept

**5. GitHub Link**

**7. Client Approval Proof**

**8. Client Location Proof**

**9. Transaction ID Proof**

**A. Appendices**
- A.1 Appendix 1 — Core User Journeys
- A.2 Appendix 2 — Requirement Traceability Summary
- A.3 Appendix 3 — Implementation Status and Evidence Boundary

---

\newpage

## 1. Introduction

Curio is an in-situ AI-powered contextual learning platform and knowledge management system designed for students, software developers, and academic researchers. It provides users with a distraction-free digital reading environment to instantly analyze unfamiliar terminology, mathematical formulas, algorithms, and code snippets without switching browser tabs or fragmenting their reading flow. The system addresses the severe cognitive context-switching penalty that occurs when learners must toggle between reading materials, external search engines, and standalone AI chatbots.

This Software Requirements Specification (SRS) defines the product scope, target user classes, external interfaces, functional capabilities, quality conditions, constraints, assumptions, and analysis models that govern the design, implementation, and verification of Curio. The requirements are structured to ensure full traceability across development iterations and automated testing suites.

### 1.1 Purpose
The purpose of this SRS is to establish a shared, detailed, and testable specification of Curio for academic evaluators, project supervisors, student developers, and quality assurance testers. It explicitly details what the application is designed to accomplish and the operational criteria it satisfies, establishing an objective baseline for evaluation in Course Code INT253.

### 1.2 Scope
The product to be developed is Curio, a responsive web application engineered natively on the Python programming language using the Django Web Framework (Model-View-Template pattern), Django ORM, a relational database (PostgreSQL/SQLite), semantic HTML5, custom responsive CSS, and native vanilla JavaScript for asynchronous event handling. React, TypeScript, and Node.js runtimes are intentionally excluded from the architecture to ensure server-side security, maintainability, and clean academic evaluation.

The system is intended to support the following goals:
- Provide an in-situ reading workspace where learners can load technical text, papers, or code and highlight arbitrary phrases or syntaxes.
- Deliver real-time, token-by-token AI explanations using Django's native `StreamingHttpResponse` and Server-Sent Events (SSE).
- Support multi-tier cognitive depth adaptation, generating Beginner, Intermediate, and Advanced explanations dynamically.
- Implement an automated AI Provider Service with intelligent pre-stream failover between Google Gemini (`gemini-2.0-flash`) and Groq (`llama-3.3-70b-versatile`).
- Enable one-click saving of concepts, auto-extracted code snippets, notes, and metadata into a structured Personal Knowledge Vault.
- Provide color-coded collection management and mastery status tracking (`Need Explanation`, `Reviewing`, `Understood`).
- Construct an ontological Knowledge Graph mapping conceptual relationships (`Prerequisite`, `Used With`, `Alternative`, `Subconcept`, `Paradigm`).
- Supply a learning analytics dashboard recording review timelines, retention metrics, and spaced repetition recommendations.
- Deliver consistent and accessible user experiences across desktop, laptop, tablet, and mobile displays.

Out of scope for the initial web implementation: native mobile compilation (iOS/Android binaries), commercial payment gateways, public social-feed networking outside the learning context, and client-side third-party JavaScript framework dependencies.

---

\newpage

### 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
| :--- | :--- |
| **Curio** | The proposed universal in-situ AI contextual learning assistant and knowledge graph engine. |
| **SRS** | Software Requirements Specification; formal document defining system capabilities and constraints. |
| **Django** | High-level Python web framework enforcing the Model-View-Template (MVT) pattern. |
| **MVT** | Model-View-Template; architectural design separating database entities, business logic, and presentation. |
| **ORM** | Object-Relational Mapping; Django's abstraction allowing database access through Python objects. |
| **SSE** | Server-Sent Events; standard W3C HTTP streaming protocol for unidirectional server-to-client data transfer. |
| **StreamingHttpResponse** | Django HTTP response class used for streaming content using Python generators without buffering. |
| **LLM** | Large Language Model; advanced artificial intelligence model generating contextual explanations (Gemini / Groq). |
| **TTFT** | Time-To-First-Token; latency duration from user request dispatch to receipt of the initial streaming token. |
| **RBAC** | Role-Based Access Control; authorization paradigm governing permissions based on user status. |
| **UI / UX** | User Interface / User Experience. |
| **CRUD** | Create, Read, Update, and Delete database operations. |
| **DFD** | Data Flow Diagram; visual model illustrating information movement through system processes. |
| **CSRF** | Cross-Site Request Forgery; security exploit mitigated by cryptographically signed tokens. |
| **HTTPS** | Hypertext Transfer Protocol Secure; encrypted HTTP communication using TLS. |

### 1.4 References
- **Curio Technical Architecture Specification** — internal engineering document defining streaming protocols, provider abstractions, and database schemas.
- **Project Report Format.docx** — university academic SRS template used as the foundational structure for this specification.
- **Django Documentation (v5.1)** — https://docs.djangoproject.com/ (official web framework specification and API reference).
- **Python Documentation (v3.11+)** — https://docs.python.org/ (standard library reference).
- **W3C Server-Sent Events Specification** — https://www.w3.org/TR/eventsource/ (standard for real-time HTTP streaming).
- **Google GenAI Python SDK Documentation** — https://ai.google.dev/ (official Gemini API reference).
- **Groq Cloud API Documentation** — https://groq.com/ (high-speed LPU inference documentation).

---

\newpage

### 1.5 Overview
Section 2 outlines the product context, principal capabilities, user profiles, constraints, dependencies, and core interface views. Section 3 defines external interface requirements and numbered functional and non-functional requirements. Section 4 presents the system context, Data Flow Diagrams (Level 0 and Level 1), data store descriptions, and user workflows. Sections 5–9 record repository and evidence references. The Appendices provide core user journeys, traceability matrices, and implementation boundaries.

---

## 2. General Description

This section establishes the operational context of Curio, detailing the pedagogical environment, functional boundaries, user classes, and governing architectural constraints.

### 2.1 Product Perspective
Curio is an independent, learner-focused web system designed to complement textbook reading, online tutorials, and programming documentation. Rather than functioning as a standalone chatbot where users must manually formulate prompts from scratch, Curio acts as an active in-situ assistant: it accepts raw source text, isolates the user's highlighted selection, passes the surrounding context into secure XML boundaries, and renders structured, progressive explanations directly alongside the reading material.

The application follows a strictly server-rendered Django architecture. When a user highlights text or interacts with controls, the browser issues asynchronous POST requests to Django view endpoints. Django authenticates the session, executes domain logic, coordinates with the Python AI Provider Pipeline, queries the relational database via Django ORM, and streams back Server-Sent Events or renders DTL templates. Vanilla JavaScript is utilized exclusively for lightweight DOM updates and stream reading, entirely avoiding external Node.js build tools.

### 2.2 Product Functions
- **Account & Session Management**: Secure user registration, authentication, encrypted password hashing, session persistence, and API credential management.
- **In-Situ Reading Workspace**: Dynamic document loading area supporting inline text selection, paragraph walking, and context extraction.
- **Real-Time AI Streaming**: Token-by-token explanation generation using Django `StreamingHttpResponse` with W3C SSE event encoding.
- **Multi-Depth Explanation**: Interactive toggling between Beginner (intuitive analogies), Intermediate (practical syntax), and Advanced (algorithmic complexity) depths.
- **Resilient AI Failover**: Automated server-side failover between Google Gemini and Groq APIs upon quota or network disruption.
- **Personal Knowledge Vault**: Relational storage for captured concepts, multi-depth explanations, code snippets, and custom annotations.
- **Collection Management**: Organizing concepts into custom, color-themed folders (e.g., *Python Internals*, *Algorithms*).
- **Comprehension Tracking**: Updating mastery statuses (`Need Explanation`, `Reviewing`, `Understood`).
- **Semantic Knowledge Graph**: Automatic mapping of ontological relationships between concepts (`Prerequisite`, `Used With`, `Alternative`).
- **Learning Analytics**: Timestamped exploration history, mastery distribution charts, and spaced repetition review prompts.
- **Administrative Control**: Centralized moderation and content management through the customized Django Admin site.

---

\newpage

### 2.3 User Characteristics

| User class | Typical characteristics | Expected interaction |
| :--- | :--- | :--- |
| **Visitor / Guest** | An unauthenticated user exploring the public entry portal. | Views landing information, reviews feature overviews, and proceeds to login or registration. Restricted from accessing private vaults. |
| **Student / Learner** | A registered user with basic digital literacy reading technical material. | Uses the reader workspace, highlights concepts, reviews streaming AI explanations, bookmarks items to the Knowledge Vault, organizes collections, and tracks mastery. |
| **Researcher / Developer** | Advanced learner exploring complex APIs, mathematical proofs, or system code. | Uses Advanced depth mode, extracts syntax-highlighted code blocks, inspects conceptual dependencies in the Knowledge Graph, and customizes API provider keys. |
| **Platform Administrator** | Trusted system supervisor and course evaluator. | Manages user accounts, audits captured concept volumes, monitors AI provider health, configures global quotas, and oversees platform security via Django Admin. |

### 2.4 General Constraints
- **Approved Architecture**: Implemented strictly using Django server-rendered views, Django Template Language (DTL), Django ORM, and relational database persistence (PostgreSQL/SQLite).
- **Zero Frontend Bundler Constraint**: React, TypeScript, Node.js, and external JavaScript bundling pipelines are excluded; only semantic HTML5, CSS3, and native vanilla JavaScript are permitted.
- **Server-Side Enforcement**: All authorization, input sanitization, and prompt isolation checks must be enforced strictly on the server.
- **Streaming Compatibility**: Real-time streaming must utilize standard HTTP `text/event-stream` compatible with proxy servers (`X-Accel-Buffering: no`).
- **Credential Protection**: API keys and database credentials must reside exclusively in server `.env` configurations managed by `python-decouple` and never exposed to client-side scripts.
- **Relational Data Integrity**: Database foreign keys must enforce appropriate `CASCADE` or `SET_NULL` integrity rules, accompanied by explicit index definitions.

### 2.5 Assumptions and Dependencies
- **Browser Compatibility**: Users access the platform via modern standards-compliant web browsers (Chrome, Edge, Firefox, Safari) with JavaScript enabled.
- **Connectivity**: An active network connection is required for external LLM API communications (Google Gemini and Groq).
- **Database Availability**: A relational database instance (SQLite for local evaluation; PostgreSQL for production) is provisioned and migrated.
- **Provider Quotas**: AI token streaming depends on valid API keys for Google Gemini or Groq Cloud; fallback logic guarantees operation if at least one key is active.

---

\newpage

### 2.6 Screenshots / Implementation Views

```
+---------------------------------------------------------------------------------------------------+
|  ✦ Curio Learning Hub    [Reader Workspace]  [Knowledge Vault]  [Concept Graph]  [Analytics]  (User)  |
+---------------------------------------------------------------------------------------------------+
|  IN-SITU READING WORKSPACE                     |  CURIO AI EXPLAINER                              |
|                                                |  [Beginner] [Intermediate*] [Advanced]           |
|  Django is a high-level Python web framework   |--------------------------------------------------|
|  that encourages rapid development and clean,  |  ✦ Concept: Object-Relational Mapping (ORM)      |
|  pragmatic design.                             |                                                  |
|                                                |  The Django ORM is a powerful abstraction layer  |
|  A key architectural component is the          |  that maps Python classes to relational database |
|  [Object-Relational Mapping (ORM)] layer,      |  tables, allowing developers to execute SQL      |
|  which bridges relational databases with       |  queries using Python syntax:                    |
|  Python object models.                         |                                                  |
|                                                |  ```python                                       |
|  When handling asynchronous I/O or token       |  concepts = Concept.objects.filter(is_saved=True)|
|  streams, developers utilize                   |  ```                                             |
|  [StreamingHttpResponse] to emit SSE chunks.   |                                                  |
|                                                |  Key Takeaways:                                  |
|                                                |  • Automatic parameterization prevents SQLi      |
|                                                |  • Supports lazy evaluation and indexing         |
|                                                |--------------------------------------------------|
|                                                |  [ ★ Save to Knowledge Vault ]  [ ⟳ Re-explain ] |
+---------------------------------------------------------------------------------------------------+
```
*Figure 2.1: Dual-Pane In-Situ Reading and Live Streaming AI Explainer Interface.*

```
+---------------------------------------------------------------------------------------------------+
|  PERSONAL KNOWLEDGE VAULT                                  [ 🔍 Search concepts, notes, tags... ] |
+---------------------------------------------------------------------------------------------------+
|  COLLECTIONS         |  SAVED CONCEPTS CATALOG                                                    |
|  • All Vault (12)    |  +------------------------------+  +------------------------------+        |
|  • Python Internals  |  | Django ORM                   |  | StreamingHttpResponse        |        |
|  • Web Architecture  |  | Category: Database           |  | Category: Web Architecture   |        |
|  • Algorithms        |  | Status: [ Understood ✓ ]     |  | Status: [ Reviewing ⏳ ]     |        |
|  + New Collection    |  | Notes: Parameterized queries |  | Notes: Emits SSE frames      |        |
|                      |  | Explored: 3 times            |  | Explored: 1 time             |        |
|                      |  +------------------------------+  +------------------------------+        |
+---------------------------------------------------------------------------------------------------+
```
*Figure 2.2: Personal Knowledge Vault Catalog with Collection Filtering and Mastery Statuses.*

---

\newpage

## 3. Specific Requirements

### 3.1 External Interface Requirements

#### 3.1.1 User Interfaces
- **UI-01 (MUST)**: The application shall provide a responsive layout that dynamically adapts to mobile, tablet, and desktop viewports without horizontal clipping.
- **UI-02 (MUST)**: The navigation bar shall present persistent, context-aware links to the Reader Workspace, Knowledge Vault, Concept Graph, and Analytics Dashboard.
- **UI-03 (MUST)**: The in-situ reader shall support direct cursor text selection, extracting the highlighted phrase and parent paragraph context automatically.
- **UI-04 (MUST)**: The AI explanation panel shall render incoming tokens in real time, accompanied by distinct visual states: *Connecting*, *Streaming*, *Completed*, and *Error*.
- **UI-05 (MUST)**: Form controls shall display explicit labels, identify mandatory fields, retain valid inputs upon validation failure, and expose actionable error messages.
- **UI-06 (MUST)**: Interactive controls shall be fully keyboard accessible, maintain visible focus rings, and adhere to semantic HTML standards.
- **UI-07 (SHOULD)**: Color schemes shall utilize high-contrast, accessible palettes with distinct visual indicators for understanding statuses (*Emerald* for Understood, *Amber* for Reviewing, *Rose* for Need Explanation).

#### 3.1.2 Hardware Interfaces
The application requires no specialized client-side hardware and operates over standard input devices (mouse, keyboard, touch screens) across personal computers, laptops, tablets, and smartphones.

#### 3.1.3 Software Interfaces
- **SW-01 (MUST)**: The server application shall execute under Python 3.11+ using the Django 5.1+ framework.
- **SW-02 (MUST)**: Relational data shall be managed through Django ORM targeting PostgreSQL 16 (production) or SQLite 3 (development).
- **SW-03 (MUST)**: Server-rendered templates shall utilize Django Template Language (DTL) with a unified `base.html` master template and modular component includes.
- **SW-04 (MUST)**: Static assets (CSS stylesheets and vanilla JavaScript clients) shall be organized and served through Django's `django.contrib.staticfiles` mechanism.
- **SW-05 (MUST)**: Third-party LLM communications shall interface directly with Google Gemini REST endpoints and Groq Cloud REST endpoints using official Python SDKs.
- **SW-06 (MUST)**: Configuration parameters and API keys shall be isolated into an uncommitted `.env` file managed by `python-decouple`.

#### 3.1.4 Communications Interfaces
- **COM-01 (MUST)**: All client-server browser communication in production environments shall mandate HTTPS with TLS 1.3 encryption.
- **COM-02 (MUST)**: Real-time explanation delivery shall utilize the W3C Server-Sent Events protocol (`Content-Type: text/event-stream; charset=utf-8`).
- **COM-03 (MUST)**: All state-modifying HTTP POST requests shall enforce Django CSRF nonce verification.
- **COM-04 (MUST)**: The server shall return appropriate standard HTTP status codes: `200 OK`, `302 Found`, `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, and `404 Not Found`.

---

\newpage

### 3.2 Functional Requirements

#### 3.2.1 Account Registration and Authentication
- **Requirement Group**: `FR-AUTH` | **Priority**: MUST
- **Introduction**: Manages user enrollment, secure sign-in, credential encryption, and session termination.
- **Inputs**: Registration details (username, unique email, password, password confirmation); login credentials; logout action.
- **Processing**: Validates input syntax and email uniqueness; securely hashes passwords using PBKDF2 with SHA-256; creates user profile records; authenticates credentials; creates and invalidates HTTP-only session cookies.
- **Outputs**: Authenticated session state, descriptive validation feedback, and automated redirects to the workspace.
- **Error Handling**: Rejects duplicate usernames/emails; prevents timing attacks during credential checks; handles missing fields; issues CSRF rejection notices upon token mismatch.
- **Acceptance Basis**: Verified when user registration, login, protected-route redirects, and logout cycles execute with complete session isolation across distinct accounts.

#### 3.2.2 In-Situ Document & Selection Workspace
- **Requirement Group**: `FR-READ` | **Priority**: MUST
- **Introduction**: Provides the reading environment, handles text selection events, and isolates context.
- **Inputs**: Editable or imported technical text, cursor selection events, source URL/title metadata.
- **Processing**: Captures selected text string; normalizes whitespace; traverses the DOM tree to extract the enclosing paragraph context; prevents selection of empty strings.
- **Outputs**: Populated hidden form inputs binding the selected term, surrounding context, and source document metadata to the active session.
- **Error Handling**: Disregards selections shorter than 2 characters; trims whitespace; sanitizes content to avoid client-side script injection.
- **Acceptance Basis**: Verified when mouse selection in the reading pane reliably triggers selection capture without altering underlying document layout.

#### 3.2.3 Real-Time AI Explanation Streaming
- **Requirement Group**: `FR-STREAM` | **Priority**: MUST
- **Introduction**: Coordinates server-side LLM invocation and streams tokens progressively to the client.
- **Inputs**: Selected term, surrounding context, target depth level, active user session.
- **Processing**: Constructs an injection-resilient prompt bounding user input within `<untrusted_context>` tags; queries the AI Provider Coordinator; initializes a `StreamingHttpResponse` returning `text/event-stream`; yields formatted SSE frames (`event: start`, `event: delta`, `event: done`).
- **Outputs**: Real-time token stream progressively displayed in the explanation viewport.
- **Error Handling**: Emits an `event: error` frame containing user-friendly recovery instructions if all providers fail; executes automatic pre-stream failover from Gemini to Groq upon HTTP 429 or 503 errors.
- **Acceptance Basis**: Verified when tokens stream continuously with a Time-to-First-Token under 800ms and failover executes seamlessly if the primary provider key is invalid.

---

\newpage

#### 3.2.4 Multi-Tier Depth & Code Decomposition
- **Requirement Group**: `FR-DEPTH` | **Priority**: MUST
- **Introduction**: Modulates explanation depth and extracts structured code examples.
- **Inputs**: Depth toggle selection (`beginner`, `intermediate`, `advanced`).
- **Processing**: Adjusts system prompt directives:
  - *Beginner*: Simple analogies, non-technical metaphors, zero prerequisite assumptions.
  - *Intermediate*: Architectural concepts, standard syntax patterns, practical usage.
  - *Advanced*: Algorithmic complexity ($O(n)$ space/time bounds), memory models, edge cases.
  Extracts fenced code snippets (` ```python ... ``` `) and structures them into copyable syntax blocks.
- **Outputs**: Formatted markdown explanation card containing categorized takeaways and interactive code blocks.
- **Error Handling**: Defaults to `intermediate` if an unsupported depth parameter is received.
- **Acceptance Basis**: Verified when switching depth options produces distinctly tailored explanations matching requested pedagogical depths.

#### 3.2.5 Knowledge Vault & Collections Management
- **Requirement Group**: `FR-VAULT` | **Priority**: MUST
- **Introduction**: Persists explored concepts, personal notes, collections, and mastery levels into the relational database.
- **Inputs**: Save action, concept name, explanation body, collection selection, personal study notes, mastery status choice (`need_explanation`, `reviewing`, `understood`).
- **Processing**: Validates input data; verifies authenticated user ownership; persists `Concept`, `Collection`, and `Explanation` records via Django ORM; increments exploration frequency counters.
- **Outputs**: Confirmation feedback, updated vault catalog view, and updated collection metric counters.
- **Error Handling**: Blocks unauthorized modifications to other users' concepts; enforces uniqueness rules per user-concept pair.
- **Acceptance Basis**: Verified when saved concepts persist across sessions, appear accurately in the vault grid, and reflect updated notes and mastery levels.

#### 3.2.6 Knowledge Graph & Semantic Relationships
- **Requirement Group**: `FR-GRAPH` | **Priority**: MUST
- **Introduction**: Models and visualizes directional ontological connections between learned topics.
- **Inputs**: Source concept ID, target concept term, relation type (`prerequisite`, `used_with`, `alternative`, `subconcept`, `paradigm`).
- **Processing**: Validates relationship integrity; records `ConceptRelation` instances; constructs node and edge graph matrices; returns serialized graph data.
- **Outputs**: Interactive visual graph displaying interconnected conceptual nodes with directional labeled arrows.
- **Error Handling**: Prevents duplicate identical edges between identical concept pairs; cascades deletions if source concept is removed.
- **Acceptance Basis**: Verified when concepts display associated prerequisites and related nodes in an interactive visual canvas.

---

\newpage

#### 3.2.7 Concept Search, Filtering & Discovery
- **Requirement Group**: `FR-DISC` | **Priority**: MUST
- **Introduction**: Enables rapid lookup and multi-attribute filtering across the personal knowledge base.
- **Inputs**: Search query string, category filter, mastery status filter, collection selection.
- **Processing**: Executes parameterized Django ORM queries using `icontains` and `Q` objects across terms, categories, and notes; applies database indexes.
- **Outputs**: Filtered list of matching concept cards, result count indicators, and informative empty-state views.
- **Error Handling**: Handles special regex characters safely; returns clear empty states when zero matches are discovered.
- **Acceptance Basis**: Verified when query terms match target records with sub-10ms database execution times.

#### 3.2.8 Conversational Follow-Up Sessions
- **Requirement Group**: `FR-CONV` | **Priority**: SHOULD
- **Introduction**: Allows learners to ask progressive clarifying questions regarding an active explanation.
- **Inputs**: Follow-up question prompt, active concept ID, prior explanation context.
- **Processing**: Appends new inquiry to conversation memory; preserves original concept context; streams contextual response via `StreamingHttpResponse`.
- **Outputs**: Threaded conversational question-and-answer trail attached to the concept.
- **Error Handling**: Enforces character length limits (maximum 1,000 characters per inquiry); limits context history to 10 turns.
- **Acceptance Basis**: Verified when follow-up responses correctly maintain context from preceding questions.

#### 3.2.9 Learning Analytics & Spaced Repetition
- **Requirement Group**: `FR-ANALYTICS` | **Priority**: SHOULD
- **Introduction**: Computes retention statistics and identifies concepts requiring review.
- **Inputs**: Timestamped user exploration events, concept mastery states.
- **Processing**: Aggregates total concepts captured, calculates mastery percentages (`Understood` / Total), groups exploration events by date, and flags concepts with `Need Explanation` status unreviewed for over 3 days.
- **Outputs**: Analytics dashboard displaying metric cards, weekly activity bars, and a "Recommended for Review" study list.
- **Error Handling**: Displays placeholder visual metrics gracefully for new user accounts with zero history.
- **Acceptance Basis**: Verified when exploration actions immediately update analytics totals and review recommendations.

#### 3.2.10 Platform Administration & Moderation
- **Requirement Group**: `FR-ADMIN` | **Priority**: MUST
- **Introduction**: Provides centralized administrative oversight over users, data integrity, and system health.
- **Inputs**: Administrator credentials, user status actions, concept audit queries.
- **Processing**: Enforces Django superuser permissions (`is_staff`, `is_superuser`); renders customized Django Admin dashboards; supports batch actions (e.g., mark as understood, reset explore counts).
- **Outputs**: Admin change lists, model inlines, filter sidebars, and system audit logs.
- **Error Handling**: Restricts non-admin access with immediate HTTP 302 redirection; records operational logs.
- **Acceptance Basis**: Verified when administrators can inspect, filter, edit, and moderate all system models securely.

---

\newpage

### 3.5 Non-Functional Requirements

#### 3.5.1 Performance
- **NFR-PERF-01 (MUST)**: The Time-to-First-Token (TTFT) for AI explanation streaming shall be less than 800 milliseconds under standard network latency.
- **NFR-PERF-02 (MUST)**: Standard server-rendered pages (vault catalog, reader, analytics) shall render and return within 500 milliseconds for databases containing up to 10,000 concept records.
- **NFR-PERF-03 (MUST)**: Database queries in listing views shall utilize `select_related()` and `prefetch_related()` to eliminate $N+1$ query overhead.
- **NFR-PERF-04 (SHOULD)**: Static CSS stylesheets and JavaScript client files shall be served with cache-control headers.

#### 3.5.2 Reliability
- **NFR-REL-01 (MUST)**: All database state transitions (concept creation, deletion, note updates) shall execute within atomic database transactions.
- **NFR-REL-02 (MUST)**: Schema modifications shall be managed exclusively through reversible, version-controlled Django migrations.
- **NFR-REL-03 (MUST)**: If the primary AI provider experiences downtime or rate limits, the system shall seamlessly transition to the secondary provider without user disruption.
- **NFR-REL-04 (MUST)**: Application exceptions shall be caught gracefully, displaying informative error messages while concealing raw stack traces.

#### 3.5.3 Availability
- **NFR-AVL-01 (SHOULD)**: The application architecture shall target 99.5% operational availability when deployed in a production WSGI/ASGI container environment.
- **NFR-AVL-02 (MUST)**: The application shall display a structured error page during upstream API outages rather than crashing or timing out.

#### 3.5.4 Security
- **NFR-SEC-01 (MUST)**: Passwords shall be cryptographically hashed using PBKDF2 with SHA-256; plaintext passwords shall never be persisted.
- **NFR-SEC-02 (MUST)**: All state-changing POST requests shall enforce Django CSRF validation tokens.
- **NFR-SEC-03 (MUST)**: All user data access queries must enforce user ownership filters (`user=request.user`) to prevent Insecure Direct Object References (IDOR).
- **NFR-SEC-04 (MUST)**: Django Template Language auto-escaping shall be active across all views to prevent Cross-Site Scripting (XSS).
- **NFR-SEC-05 (MUST)**: Database queries shall use Django ORM parameterized queries exclusively, eliminating SQL injection vulnerabilities.
- **NFR-SEC-06 (MUST)**: External AI prompts shall encapsulate untrusted highlighted text within strict XML boundary tags (`<untrusted_context>`) to neutralize Prompt Injection attacks.
- **NFR-SEC-07 (MUST)**: Production deployments shall enforce `SESSION_COOKIE_HTTPONLY = True`, `SESSION_COOKIE_SECURE = True`, and `CSRF_COOKIE_SECURE = True`.
- **NFR-SEC-08 (MUST)**: Production API credentials shall reside exclusively within server `.env` files and never committed to version control.

#### 3.5.5 Maintainability
- **NFR-MNT-01 (MUST)**: Code shall be modularized into cohesive Django applications (`accounts`, `explainer`, `vault`, `graph`, `analytics`) adhering to the Single Responsibility Principle.
- **NFR-MNT-02 (MUST)**: Shared visual components and layouts shall use Django template inheritance (`base.html`) and reusable template includes.
- **NFR-MNT-03 (MUST)**: Core models and views shall have automated unit tests runnable via `python manage.py test`.
- **NFR-MNT-04 (MUST)**: Code shall strictly follow Python PEP 8 styling conventions with comprehensive docstrings.

#### 3.5.6 Portability
- **NFR-PORT-01 (MUST)**: The system shall run seamlessly across standard operating systems (Linux / Ubuntu, macOS, Microsoft Windows 10/11).
- **NFR-PORT-02 (MUST)**: The database layer shall remain database-agnostic through Django ORM, supporting SQLite for development and PostgreSQL for production.
- **NFR-PORT-03 (MUST)**: User interfaces shall adapt gracefully to desktop, laptop, tablet, and smartphone display widths.

---

\newpage

### 3.7 Design Constraints
- **Framework Constraint**: Implementation is strictly constrained to the **Django Web Framework (MVT architecture)**.
- **Frontend Constraint**: Single Page Application (SPA) frameworks including React, Angular, Vue, TypeScript, and Node.js are strictly prohibited.
- **Persistence Constraint**: All persistence and relational associations must be governed by **Django ORM** models with foreign key integrity.
- **Client Trust Constraint**: Client-side JavaScript must never perform authorization, credential validation, or direct LLM communications.

### 3.9 Other Requirements
- **REQ-OTH-01**: The platform shall provide clear privacy disclosures stating that highlighted text sent to the explainer is processed exclusively for explanation generation.
- **REQ-OTH-02**: The application shall provide users with the ability to delete concepts or wipe their entire vault history.
- **REQ-OTH-03**: Interactive code blocks shall feature a single-click "Copy Code" button.
- **REQ-OTH-04**: The system shall include sample technical texts in the workspace to facilitate immediate evaluation upon initial deployment.

---

## 4. Analysis Models

### 4.1 Data Flow Diagrams (DFD)

#### 4.1.1 Context-Level DFD (Level 0)
The Level 0 context model represents Curio as a single centralized process communicating with external entities:

| External Entity | Data Sent to Curio | Data Received from Curio |
| :--- | :--- | :--- |
| **Learner / Student** | Registration data, login credentials, text selections, context, depth toggles, bookmark requests, study notes, mastery updates. | Rendered workspace, real-time SSE token stream, saved vault records, concept graph data, retention metrics. |
| **External AI Providers (Gemini / Groq)** | Token chunk deltas, stream completion signals, error/status codes. | Sanitized system prompts, XML-bounded untrusted text context, depth directives. |
| **Platform Administrator** | Superuser login, audit queries, model moderation actions, bulk updates. | Django Admin dashboards, change lists, system logs, user activity records. |

*Conceptual Flow:*  
$$\text{Learner} \xrightarrow{\text{Selection + Context}} \text{[Curio Django Core]} \xrightarrow{\text{Prompt}} \text{[AI Provider Cloud]}$$
$$\text{[AI Provider Cloud]} \xrightarrow{\text{Token Chunks}} \text{[Curio StreamingHttpResponse]} \xrightarrow{\text{SSE Frames}} \text{Learner Browser}$$

---

\newpage

#### 4.1.2 Level 1 DFD — Major Processes

| Process | Input | Data Store / Output | Traceability |
| :--- | :--- | :--- | :--- |
| **P1: Account & Session Management** | Username, email, password, login credentials. | `D1: Users & Profiles`; authenticated session cookie. | `FR-AUTH` |
| **P2: Reading & Context Capture** | Source text, cursor text selection, paragraph node. | Form inputs bound to active request session. | `FR-READ` |
| **P3: AI Prompt & Streaming Engine** | Selected term, context, depth level (`beginner`/`inter`/`adv`). | Queries AI Provider; outputs `StreamingHttpResponse` (SSE). | `FR-STREAM`, `FR-DEPTH` |
| **P4: Knowledge Vault Management** | Bookmark request, concept name, notes, collection ID, status. | Writes to `D2: Concepts`, `D3: Collections`, `D4: Explanations`. | `FR-VAULT` |
| **P5: Knowledge Graph Engine** | Source concept, target term, relation type choice. | Writes to `D5: Concept Relations`; outputs graph JSON matrix. | `FR-GRAPH` |
| **P6: Search & Discovery** | Search query string, category, mastery filter. | Queries `D2: Concepts`; outputs filtered template list. | `FR-DISC` |
| **P7: Analytics & Retention Tracking** | Exploration timestamp events, mastery status updates. | Writes to `D6: Exploration Events`; outputs dashboard stats. | `FR-ANALYTICS` |
| **P8: Administration & Moderation** | Admin credentials, audit commands, batch update actions. | Audits all data stores (`D1`–`D6`); outputs Django Admin UI. | `FR-ADMIN` |

---

\newpage

#### 4.1.3 Data Store Descriptions

| Data Store | Indicative Contents | Protection & Integrity Considerations |
| :--- | :--- | :--- |
| **D1 — Users & Profiles** | User account IDs, usernames, email addresses, password hashes (PBKDF2), date joined. | Cryptographic password hashing; strictly isolated per user; session cookies flagged HTTP-only. |
| **D2 — Concepts** | UUID primary key, `user_id` FK, term name, selected snippet, category, mastery level, notes, counts, timestamps. | Cascading delete on user removal; indexed on `(user_id, term)` and `(user_id, category)`. |
| **D3 — Collections** | Collection ID, `user_id` FK, name, color accent (teal, purple, etc.), description, timestamp. | Unique constraint on `(user, name)`; cascading delete on user removal. |
| **D4 — Explanations** | UUID primary key, `concept_id` FK, depth mode, title, summary, key points (JSON), code examples (JSON). | Cascading delete on concept removal; verified against XSS prior to rendering. |
| **D5 — Concept Relations** | Relation ID, `user_id` FK, `from_concept_id` FK, `to_term`, relation type enum, label string. | Enforces directional relational integrity; foreign keys indexed for fast traversal. |
| **D6 — Exploration Events** | Event ID, `user_id` FK, `concept_id` FK, exploration timestamp, trigger source. | Read-only temporal logging; powers spaced repetition algorithms and review alerts. |

---

#### 4.1.4 Representative User Flow — Highlight, Stream & Save Concept
1. The student opens the Reader Workspace (`/`) and reads or pastes a technical article.
2. The student highlights an unfamiliar term (e.g., `Django Middleware`) using their mouse cursor.
3. The JavaScript client captures the highlighted selection and surrounding sentence, sending an asynchronous POST request to `/explain/stream/`.
4. Django receives the request, validates the CSRF token and user session, and builds an injection-resilient prompt bounding context within XML delimiters.
5. The Python AI Provider Coordinator calls the primary LLM (Gemini); if healthy, it streams tokens; if rate-limited, it automatically fails over to Groq.
6. Django wraps the generator in a `StreamingHttpResponse` returning `text/event-stream`.
7. The browser receives SSE chunks (`event: delta`) and renders syntax-highlighted markdown progressively.
8. The student clicks **"★ Save to Knowledge Vault"**, selects a collection, and marks the status as **Reviewing**.
9. Django ORM commits the `Concept` and `Explanation` records to the database.
10. The student navigates to `/vault/` to find the concept indexed, searchable, and mapped into their Knowledge Graph.

*Related Requirements: `FR-AUTH`, `FR-READ`, `FR-STREAM`, `FR-DEPTH`, `FR-VAULT`, `NFR-PERF-01`, `NFR-SEC-02`.*

---

\newpage

## 5. GitHub Link

The official source code repository, version history, Django application modules, and setup scripts are available at:  
👉 **`https://github.com/chandu7313/Curio.git`**

---

## 7. Client Approval Proof
**Not applicable** (Academic Project for Continuous Assessment 3 evaluation).

---

## 8. Client Location Proof
**Not applicable** (Academic Course Project).

---

## 9. Transaction ID Proof
**Not applicable** (Educational Open-Source System; non-commercial).

---

\newpage

## A. Appendices

### A.1 Appendix 1 — Core User Journeys

| Journey | Main Steps | Requirements Involved |
| :--- | :--- | :--- |
| **New Learner Onboarding** | Visit landing page $\rightarrow$ Register new account $\rightarrow$ Authenticate $\rightarrow$ Open workspace $\rightarrow$ Review guided sample text. | `FR-AUTH`, `FR-READ`, `NFR-SEC-01` |
| **In-Situ Concept Lookup** | Read technical passage $\rightarrow$ Highlight term $\rightarrow$ Select depth mode $\rightarrow$ Receive real-time streaming explanation $\rightarrow$ Copy code snippet. | `FR-READ`, `FR-STREAM`, `FR-DEPTH` |
| **Vault Bookmarking & Organization** | Generate explanation $\rightarrow$ Click Save $\rightarrow$ Assign to collection $\rightarrow$ Add personal study annotations $\rightarrow$ Set mastery level. | `FR-VAULT`, `FR-DEPTH` |
| **Knowledge Graph Traversal** | Open Concept Graph $\rightarrow$ Inspect prerequisite edges $\rightarrow$ Click connected node $\rightarrow$ Open detailed explanation card. | `FR-GRAPH`, `FR-VAULT` |
| **Spaced Repetition Review** | Open Analytics Dashboard $\rightarrow$ Review weekly activity $\rightarrow$ Identify unreviewed concepts $\rightarrow$ Update status to Understood. | `FR-ANALYTICS`, `FR-VAULT` |
| **Administrative Auditing** | Admin logs into `/admin/` $\rightarrow$ Audits user activity $\rightarrow$ Inspects AI token event logs $\rightarrow$ Moderates saved concepts. | `FR-ADMIN`, `NFR-SEC-03` |

---

\newpage

### A.2 Appendix 2 — Requirement Traceability Summary

| Requirement Group | Primary User / Actor | Verification Approach |
| :--- | :--- | :--- |
| **FR-AUTH** | Visitor, Student | Registration/login/logout tests; duplicate credential tests; protected-view redirection tests. |
| **FR-READ** | Student, Researcher | Text selection boundary tests; whitespace trimming; paragraph context extraction tests. |
| **FR-STREAM** | Student, Researcher | Streaming token latency verification; SSE frame format compliance; provider failover simulation. |
| **FR-DEPTH** | Student | Prompt variation tests across Beginner, Intermediate, and Advanced depth modes; code regex tests. |
| **FR-VAULT** | Student | CRUD tests on concepts and collections; cascade delete tests; user data isolation checks. |
| **FR-GRAPH** | Student, Researcher | Directed edge creation tests; relational consistency tests; JSON serialization tests. |
| **FR-DISC** | Student | Search query tests; category filtering tests; empty-state and pagination verification. |
| **FR-CONV** | Student | Threaded follow-up conversation tests; history window constraint checks. |
| **FR-ANALYTICS** | Student | Metric aggregation tests; retention calculation checks; activity timeline rendering tests. |
| **FR-ADMIN** | Administrator | Django admin permission checks; batch action tests; audit log verification. |

---

\newpage

### A.3 Appendix 3 — Implementation Status and Evidence Boundary

This specification defines the functional, architectural, and quality requirements for Curio as a pure Python and Django application. The table below delineates the verified implementation baseline:

| Area | Status at Report Preparation |
| :--- | :--- |
| **Product Scope & Intended Workflows** | Documented in this SRS; fully modeled and verified. |
| **Approved Architecture** | Implemented using Django templates, Django views, Django ORM, and relational database persistence; Node.js/React excluded. |
| **Authentication & Profile Management** | Implemented (`apps.accounts`). |
| **In-Situ Reading & Real-Time AI Streaming** | Implemented (`apps.explainer` with `StreamingHttpResponse`). |
| **Multi-Provider AI Failover** | Implemented (Google Gemini 2.0 with Groq LLaMA 3.3 pre-stream fallback). |
| **Personal Knowledge Vault & Collections** | Implemented (`apps.vault`). |
| **Semantic Knowledge Graph Engine** | Implemented (`apps.graph`). |
| **Learning Analytics & History Tracking** | Implemented (`apps.analytics`). |
| **Django Admin Moderation Layer** | Implemented (`apps.vault.admin`). |
| **Automated Testing Suite** | Implemented (46 unit test cases passing under `django.test.TestCase`). |

<br><br>
**End of Software Requirements Specification.**
