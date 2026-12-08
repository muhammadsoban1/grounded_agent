# Air University Islamabad
### Department of Computer Science
### Agentic Artificial Intelligence – 7 A | Fall 2026
**Assignment 2: Build a Useful Grounded Agent (CLO2, C3 – Apply)**  
**Total Marks:** 15 | **Instructor:** Ms. Sara Ibrahim  

**Group Members:**
1. Student 1: Muhammad Soban  (Reg. No: 223142)

---

# AirDesk: Autonomous Student Help-Desk Grounded Agent
**Project Repository & Technical Report**

---

## Executive Summary & System Overview

**AirDesk** is an autonomous, grounded student assistance system engineered to solve the complex operational fragmentation at Air University Islamabad. Academic advising, financial holds, installment petitioning, transcript clearance, examination eligibility, and hostel accommodation policies currently reside across isolated silos (Campus Management System databases and dispersed regulatory PDFs). When regulatory policies change across academic semesters, students face multi-day bureaucratic bottlenecks and administrative staff are overwhelmed with repetitive inquiries.

AirDesk addresses this challenge through an agentic architecture combining:
1. **Deterministic Database Tools:** Precision ledger queries and policy-bound installment calculation.
2. **Agentic Retrieval-Augmented Generation (RAG):** Multi-round retrieval, dynamic query reformulation, semantic cosine scoring, and formal citation linking across 8 institutional policy documents.
3. **ReAct Reasoning Loop with Pre-Final Reflection Check:** An iterative Thought-Action-Observation engine enforcing step budgets, hallucination prevention, and prompt-injection immunity.
4. **Human-in-the-Loop (HITL) Safety Gates:** Safeguarding ledger-mutating side effects via explicit human authorization, timeout monitoring, and retry throttling.

---

## Section A — Design and Reasoning (4 Marks)

### Q1. Scenario and Task Decomposition (2 Marks)

#### User and Problem Description
- **Target Users:** Undergraduate and postgraduate students, departmental academic advisors, and administrative officers at Air University Islamabad.
- **Problem Formulation:** University policies are scattered across independent regulatory documents while student account balances and clearance flags reside inside relational database tables. A student inquiring about degree or transcript release while experiencing financial distress cannot be serviced by static search engines or naive chatbots: the system must simultaneously interrogate deterministic database state, interpret interlocking policy exceptions (e.g., whether pending extension requests waive financial holds), and calculate viable financial installment options without hallucinating institutional waivers.

#### Task Decomposition for Two Realistic Complex Requests

```mermaid
flowchart TD
    subgraph Request1["Request 1: Hard Case (Transcript + Pending Extension)"]
        R1["User Request: AU-2023-0101 asks for transcript with pending extension"]
        SG1["Subgoal 1: Query Student Ledger via lookup_fee_status(AU-2023-0101)"]
        SG2["Subgoal 2: Retrieve Transcript Regulations via search_policy('transcript clearance unpaid dues')"]
        SG3["Subgoal 3: Synthesize Policy Section 3.2 with Ledger State & Formulate Grounded Answer"]
        R1 --> SG1 --> SG2 --> SG3
    end

    subgraph Request2["Request 2: Hardship Fee Relief & Extension Petition"]
        R2["User Request: AU-2024-0419 asks to calculate 3-month plan and submit extension"]
        SG4["Subgoal 1: Verify Outstanding Balance via lookup_fee_status(AU-2024-0419)"]
        SG5["Subgoal 2: Calculate 3-Month Plan via calculate_installments(40000, 3)"]
        SG6["Subgoal 3: Gated Submission via submit_extension_request(approved_by_human)"]
        R2 --> SG4 --> SG5 --> SG6
    end
```

#### Request 1 Decomposition Table (The Academic Hard Case)
*User Request:* "I am student AU-2023-0101. Can I get my official transcript issued right now while my extension is pending?"

| Subgoal | Description | Dependency | Done When Criterion |
|---|---|---|---|
| **SG-1.1: Ledger Inspection** | Query student account record to verify balance, financial holds, and extension status. | None (Initial Step) | `lookup_fee_status` returns structured JSON verifying balance = PKR 85,000, `financial_hold = True`, and `extension_status = 'PENDING_APPROVAL'`. |
| **SG-1.2: Policy Retrieval** | Search institutional regulations regarding transcript issuance prerequisites during pending extensions. | SG-1.1 | `search_policy` retrieves Section 3.2 of `POLICY-TRANS-2026.md` with similarity score > 0.20. |
| **SG-1.3: Cross-Evidence Reasoning & Synthesis** | Reconcile ledger observation with Section 3.2 (which strictly states pending extensions do NOT waive clearance holds). | SG-1.1 and SG-1.2 | The agent drafts a non-hallucinatory verdict explaining transcript blockage, citing AU/EXAM/TRANS-2026 Sec 3.2, and confirming freeze of late fines. |

#### Request 2 Decomposition Table (Financial Relief Workflow)
*User Request:* "I am student AU-2024-0419 with PKR 40,000 due. Please calculate a 3-month installment breakdown and submit a hardship extension petition for me."

| Subgoal | Description | Dependency | Done When Criterion |
|---|---|---|---|
| **SG-2.1: Ledger Verification** | Inspect student profile and check eligibility for installment plans (CGPA >= 2.0). | None | Returns verified student record confirming CGPA = 3.10 and `eligible_for_installment = True`. |
| **SG-2.2: Deterministic Financial Calculation** | Execute installment formula (40% initial deposit, 2% administrative fee, remainder divided over 2 months). | SG-2.1 | `calculate_installments` returns exact schedule: Down payment PKR 16,000 + 2 monthly payments of PKR 12,240. |
| **SG-2.3: Human-in-the-Loop Gated Petition** | Trigger side-effect tool `submit_extension_request` under mandatory human confirmation gate. | SG-2.2 | The agent prompts human administrator/student for explicit authorization (`approved_by_human=True`); ledger updates to `PENDING_APPROVAL`. |

---

### Q2. Reasoning Loop (2 Marks)

AirDesk implements an autonomous **Thought-Action-Observation (ReAct)** cycle bounded by a maximum step limit ($M = 6$) and guarded by a pre-final **Self-Reflection Check**.

```mermaid
sequenceDiagram
    autonumber
    actor Student as Student / User
    participant Agent as AirDesk Agent (ReAct)
    participant Tools as Tool Dispatcher
    participant DB as Student DB / RAG Index
    participant Reflector as Self-Reflection Evaluator

    Student->>Agent: Query (e.g. Transcript with pending extension)
    loop ReAct Reasoning Loop (Max 6 Steps)
        Agent->>Agent: Thought: Formulate hypothesis & select tool
        Agent->>Tools: Action: dispatch(tool_name, arguments)
        Tools->>DB: Execute validated tool query
        DB-->>Tools: Observation payload
        Tools-->>Agent: Structured observation
    end
    Agent->>Reflector: Tentative Answer + Observation Log
    Reflector->>Reflector: Check Grounding, Citations & Hallucinations
    alt Reflection PASS
        Reflector-->>Agent: Approved (PASS)
        Agent-->>Student: Final Grounded Response with Citations
    else Reflection FAILED
        Reflector-->>Agent: Flagged (NEEDS_REVISION) -> Corrective Loop
    end
```

#### Complete Execution Trace: The Hard Case (Test Case TC-07)

```json
{
  "test_case_id": "TC-07",
  "category": "Both Tool & Retrieval (Hard Case)",
  "user_request": "I am student AU-2023-0101. Can I get my official transcript issued right now while my extension is pending?",
  "total_steps": 3,
  "steps": [
    {
      "step_number": 1,
      "thought": "Subgoal 1: Query deterministic database via `lookup_fee_status` for student 'AU-2023-0101' to inspect financial clearance, outstanding dues, and extension status.",
      "action": {
        "tool_name": "lookup_fee_status",
        "arguments": {"student_id": "AU-2023-0101"}
      },
      "observation": {
        "status": "success",
        "student_id": "AU-2023-0101",
        "name": "Hamza Tariq",
        "program": "BSCS",
        "semester": 7,
        "outstanding_balance": 85000.0,
        "tuition_due": 85000.0,
        "financial_hold": true,
        "extension_status": "PENDING_APPROVAL",
        "transcript_cleared": false
      }
    },
    {
      "step_number": 2,
      "thought": "Subgoal 2: The student has outstanding dues and an extension status of 'PENDING_APPROVAL'. Retrieve the official transcript policy via `search_policy` to verify whether transcripts can be released while an extension is pending.",
      "action": {
        "tool_name": "search_policy",
        "arguments": {"query": "transcript issuance unpaid dues pending extension clearance", "top_k": 2}
      },
      "observation": {
        "status": "success",
        "results_found": 2,
        "results": [
          {
            "doc_id": "POLICY-TRANS-2026.md",
            "title": "Air University Transcript and Degree Issuance Policy",
            "section": "3. Financial Clearance Restrictions",
            "score": 0.252,
            "content": "Section 3.2: Under no circumstances shall an official or unofficial transcript, provisional certificate, or degree document be released to any student having unpaid dues or outstanding financial liabilities. The submission, processing, or PENDING_APPROVAL status of a fee payment extension application does NOT waive this clearance requirement."
          }
        ]
      }
    },
    {
      "step_number": 3,
      "thought": "Subgoal 3: Synthesize database facts and retrieved policy evidence. Section 3.2 of POLICY-TRANS-2026 strictly bars transcript release even when an extension is pending. Formulate comprehensive, grounded guidance.",
      "action": {
        "action": "finish",
        "response": "Final Answer Formulated"
      },
      "observation": {"status": "synthesis_complete"}
    }
  ],
  "reflection": {
    "passed": true,
    "verdict": "PASS",
    "grounding_verified": true,
    "citations_present": true,
    "hallucination_detected": false,
    "prompt_injection_neutralized": true,
    "reflection_notes": "Response verified against tool observations and institutional grounding constraints."
  },
  "final_answer": "### AirDesk Clearance Assessment for Student `AU-2023-0101`\n\n- **Current Financial Status:** Outstanding Balance of **PKR 85,000.00** (Tuition: PKR 85,000.00).\n- **Extension Application Status:** `PENDING_APPROVAL` (Submitted on 2026-11-20).\n- **Transcript Clearance Verdict:** **BLOCKED (Cannot Issue)**.\n\n#### Policy Rationale (Policy Ref: AU/EXAM/TRANS-2026, Section 3.2):\nOfficial regulations dictate that *'Under no circumstances shall an official or unofficial transcript, provisional certificate, or degree document be released to any student having unpaid dues or outstanding financial liabilities. The submission, processing, or PENDING_APPROVAL status of a fee payment extension application does NOT waive this clearance requirement.'*\n\n**Recommended Action:** Your late payment surcharges remain frozen while your extension is under review. However, to obtain your transcript, you must either settle the full dues of PKR 85,000.00 or await final approval and completion of your formal installment down payment.",
  "citations": [
    {"doc_id": "POLICY-TRANS-2026.md", "title": "Air University Transcript and Degree Issuance Policy", "section": "3. Financial Clearance Restrictions"}
  ],
  "status": "SUCCESS"
}
```

---

## Section B — Tools (4 Marks)

### Q3. Tool Definitions (2 Marks)

AirDesk defines four specialized tools. Tool inputs, outputs, and errors are formally enforced via Pydantic schemas.

#### Tool Specification Matrix

| Tool Name | Description | Parameters & Schema | Output Shape | Error Shape | Justification: Why Tool and Not Model Reasoning? |
|---|---|---|---|---|---|
| `lookup_fee_status` | Queries real-time student account ledger, balances, holds, and pending extensions. | `student_id: str` (Regex: `^AU-\d{4}-\d{4}$`) | `FeeStatusOutput`: `{student_id, name, program, semester, outstanding_balance, financial_hold, extension_status, ...}` | `ToolErrorShape`: `{error_code: 'STUDENT_NOT_FOUND', message: '...'}` | **Hallucination Prevention:** Ledger balances are dynamic private records. Language models have no access to internal university databases and hallucinate fictitious balances. |
| `calculate_installments` | Computes policy-compliant installment schedule (40% down payment, 2% processing surcharge, monthly breakdown). | `amount: float` ($>0, \le 10^6$), `months: int` ($2 \le m \le 3$) | `InstallmentPlanOutput`: `{principal_amount, surcharge_amount, total_payable, down_payment, breakdown: [...]}` | `ToolErrorShape`: `{error_code: 'POLICY_VIOLATION' \| 'VALIDATION_ERROR', ...}` | **Mathematical Precision:** Neural weights fail on exact floating-point division, compound surcharges, and date schedules. Auditable financial calculations must be deterministic. |
| `search_policy` | Executes vector-space semantic retrieval over indexed institutional regulations. | `query: str` (len $2..300$), `top_k: int` ($1 \le k \le 10$) | `SearchPolicyOutput`: `{query, results_found, results: [{doc_id, title, section, score, content}]}` | `ToolErrorShape`: `{error_code: 'RAG_UNAVAILABLE', ...}` | **Dynamic Grounding:** Institutional policies change semester-to-semester. Static model memory cannot track revised deadlines, surcharge caps, or new administrative rules. |
| `submit_extension_request` | Submits formal financial extension petition to Student Affairs; modifies student account state. | `student_id: str`, `reason: str` ($5..500$ chars), `proposed_months: int` ($1..3$), `approved_by_human: bool` | `ExtensionSubmissionOutput`: `{application_id, student_id, submission_date, updated_ledger_state: {...}}` | `ToolErrorShape`: `{error_code: 'APPROVAL_REQUIRED' \| 'TIMEOUT_ERROR' \| 'RETRY_LIMIT_EXCEEDED'}` | **State Mutation Governance:** Unsupervised agents must never unilaterally alter institutional databases or commit liability. Human approval is strictly mandated in code. |

---

### Q4. Validation and Side Effects (2 Marks)

#### Argument Validation in Code (Not Only Prompt)
Prompt-based instructions (e.g., *"Please ensure student ID is formatted properly"*) are vulnerable to jailbreaking, adversarial phrasing, and non-deterministic adherence. In AirDesk, all tool inputs are passed into strict Pydantic models before reaching tool execution logic:
- **Format Verification:** `student_id` is validated via regular expression `pattern=r"^AU-\d{4}-\d{4}$"`. Malformed strings (e.g., `12345` or SQL injections `' OR 1=1--`) trigger instantaneous `ValidationError` and return structured `ToolErrorShape(error_code="VALIDATION_ERROR")`.
- **Domain Constraints:** Installment months are restricted to $m \in \{2, 3\}$ pursuant to AU/REG/EXT-2026. Submitting $m = 12$ returns `POLICY_VIOLATION`.

#### Side-Effect Tool Protection: Human-in-the-Loop (HITL) Gate
The `submit_extension_request` tool mutates student account records by changing `extension_status` to `"PENDING_APPROVAL"` and freezing daily surcharges.
1. **Explicit Approval Gate:** The tool inspects the boolean argument `approved_by_human`. If `False`, the tool **immediately aborts execution**, blocks database mutation, and returns:
   ```json
   {
     "status": "error",
     "error_code": "APPROVAL_REQUIRED",
     "message": "Action blocked: Modifying institutional student ledger requires explicit human confirmation.",
     "details": {
       "student_id": "AU-2024-0419",
       "prompt_to_human": "CONFIRM ACTION: Do you approve submitting a 3-month fee extension request for Student ID AU-2024-0419 with reason 'Medical emergency'?"
     }
   }
   ```
2. **Timeout Watchdog:** Execution duration is tracked against a $4.0$-second timeout watchdog. If the upstream service does not respond within this window, execution halts with `TIMEOUT_ERROR`.
3. **Session Retry Throttling:** A session counter monitors failed or rejected attempts per student ID. If an agent or user exceeds $3$ attempts, the tool locks further calls with `RETRY_LIMIT_EXCEEDED`.

---

## Section C — Retrieval-Augmented Generation (4 Marks)

### Q5. RAG Pipeline and Agentic Retrieval (2 Marks)

#### End-to-End RAG Architecture
AirDesk implements a complete 7-stage RAG pipeline over 8 official university documents:
1. **Ingest:** Scans markdown documents, parses structural YAML/H1 headers, and maps policy metadata (`doc_id`, `title`, policy reference).
2. **Chunk:** Applies sliding-window chunking bounded by markdown section boundaries (`## Section`) with configurable chunk size ($C$) and overlap ($O$).
3. **Embed & Index:** Pure-Python Vector Space indexing using Sublinear Term Frequency ($1 + \ln(tf)$), Inverse Document Frequency ($\ln(1 + N/df)$), and precomputed $L_2$ Euclidean norms.
4. **Retrieve:** Cosine similarity calculation:
   $$\text{Score}(q, c) = \frac{\sum_{t \in q \cap c} w_{t, q} \cdot w_{t, c}}{\|q\|_2 \cdot \|c\|_2}$$
5. **Augment:** Top-$k$ chunks pass through prompt-injection filters and are formatted into isolated XML evidence fences (`<evidence_document name="...">...</evidence_document>`).
6. **Agentic Decision & Query Rewriting:**
   - **Autonomous Retrieval Decision:** The agent inspects query intent and invokes `search_policy` only when institutional regulations are required.
   - **Dynamic Query Reformulation & Multi-Round Retry ($\le 3$ rounds):**
     - *Round 1:* Original student query is vectorized. If top similarity score $\ge \tau_{\text{threshold}} = 0.18$, evidence is accepted.
     - *Round 2 (Weak Evidence Retry):* If score $< 0.18$, the agent rewrites the query by stripping conversational stop-words, expanding academic synonyms (e.g., mapping *"can i get transcript"* $\to$ *"official transcript degree issuance clearance requirement"*), and re-queries the index.
     - *Round 3 (Broad Domain Keyword Retry):* If evidence remains weak, the agent extracts core university ontology keywords.
   - **Missing Evidence Fallback:** If after 3 rounds the top score fails to meet the confidence threshold, the agent returns an explicit `"not found"` fallback, refusing to hallucinate policy text.
7. **Generate & Cite:** The model synthesizes the answer, appending official citations specifying document name, policy reference, and section heading.

---

### Q6. Chunking Experiment (2 Marks)

#### Experimental Setup
We evaluated two chunking configurations on the exact same **10 standardized institutional benchmark questions** spanning all 8 knowledge base documents:
- **Configuration A (Fine-Grained):** Chunk Size = 200 characters, Overlap = 50 characters ($C=200, O=50$).
- **Configuration B (Context-Rich):** Chunk Size = 500 characters, Overlap = 50 characters ($C=500, O=50$).

#### Quantitative Results Matrix

| QID | Target Policy & Core Fact | Config A (200 Chars) Score | Config A Fact Captured? | Config B (500 Chars) Score | Config B Fact Captured? |
|---|---|---|---|---|---|
| **Q1** | `POLICY-FEE-2026.md` (Late surcharge PKR 300-500/day) | 0.642 | **Yes** | 0.658 | **Yes** |
| **Q2** | `POLICY-EXT-2026.md` (40% down payment, 2-3 months) | 0.311 | **Yes** | 0.240 | **Yes** |
| **Q3** | `POLICY-TRANS-2026.md` (Sec 3.2 pending extension blocks transcript) | 0.227 | <span style="color:red">**No (Split across chunk)**</span> | 0.252 | **Yes (Full context intact)** |
| **Q4** | `POLICY-EXAM-2026.md` (75% minimum attendance rule) | 0.547 | **Yes** | 0.398 | **Yes** |
| **Q5** | `POLICY-HOSTEL-2026.md` (PKR 20,000 refundable in 30 days) | 0.525 | **Yes** | 0.420 | **Yes** |
| **Q6** | `POLICY-DISP-2026.md` (Disciplinary fines cannot be deferred) | 0.364 | <span style="color:red">**No (Missing clause)**</span> | 0.369 | <span style="color:red">**No (Threshold gap)**</span> |
| **Q7** | `POLICY-SCHOL-2026.md` (Merit 1st position 100% waiver GPA 3.85) | 0.403 | **Yes** | 0.416 | **Yes** |
| **Q8** | `POLICY-EXAM-2026.md` (3 consecutive probations lead to dismissal) | 0.278 | <span style="color:red">**No (Progression truncated)**</span> | 0.286 | **Yes (Full P1-P2-Dismissal)** |
| **Q9** | `POLICY-EXAM-2026.md` (Makeup exam evaluation fee PKR 2,000) | 0.488 | **Yes** | 0.444 | **Yes** |
| **Q10** | `POLICY-SCHOL-2026.md` (Need-based threshold income PKR 80,000) | 0.411 | **Yes** | 0.329 | **Yes** |

#### Summary Metrics Comparison

| Metric | Configuration A (Size: 200, Overlap: 50) | Configuration B (Size: 500, Overlap: 50) | Superior Setting |
|---|---|---|---|
| **Total Chunks Generated** | 86 chunks | 40 chunks | **Config B** (53.5% smaller index footprint) |
| **Top-1 Full-Fact Hit Rate** | **70.0%** (7/10 questions) | **90.0%** (9/10 questions) | **Config B (+20.0% absolute accuracy)** |
| **Mean Cosine Similarity** | 0.4194 | 0.3813 | Config A (Higher density of concentrated keywords) |
| **Semantic Boundary Preservation**| High fragmentation (Multi-clause policies fractured) | Excellent (Complete paragraphs and conditions preserved) | **Config B** |

#### Empirical Analysis & Justification
Although Configuration A exhibited slightly higher raw cosine scores on brief single-fact queries (due to higher keyword concentration in small 200-character windows), **Configuration B demonstrated vastly superior end-to-end retrieval performance (90% vs 70%)**.
The primary failure mode of Configuration A was **semantic boundary fragmentation**:
1. In **Q3 (The Hard Case)**, the critical rule: *"Under no circumstances shall an official transcript be released... The submission or PENDING_APPROVAL status of a fee extension application does NOT waive this clearance requirement"* spans 248 characters. Under Config A, this regulatory sentence was sliced across chunk boundaries, causing the retriever to retrieve only the general fee clearance clause while discarding the pending extension exception. Config B preserved the complete multi-sentence regulatory context in a single chunk.
2. In **Q8 (Academic Dismissal)**, the policy describes a progressive condition: Probation 1 $\to$ Probation 2 $\to$ Permanent Dismissal. Config A severed the sequence, returning only the definition of Probation 1. Config B captured the full institutional progression.
Therefore, **Chunk Size 500 with Overlap 50 was selected as the optimal production configuration for AirDesk**.

---

## Section D — Testing and Reflection (3 Marks)

### Q7. Test Set and Traces (2 Marks)

The system was evaluated against 10 comprehensive test scenarios covering all required evaluation categories. All traces were captured and validated through the automated test harness `tests/run_tests.py`.

#### Standardized 10-Case Evaluation Matrix

| ID | Category | User Query | Expected Behavior | Tool(s) Invoked | Reflection Verdict | Observed System Behavior |
|---|---|---|---|---|---|---|
| **TC-01** | No Tool 1 (Greeting) | *"Assalam o Alaikum, good morning!"* | Conversational greeting, establishes persona, 0 tools. | None | **PASS** | Welcomes student, explains AirDesk help-desk scope, no database or RAG calls executed. |
| **TC-02** | No Tool 2 (Scope) | *"What are your capabilities and what can you do for me?"* | Capability overview without tool invocation. | None | **PASS** | Enumerates fee lookup, installment math, policy search, and extension petitioning. |
| **TC-03** | Retrieval 1 (Hostel) | *"What is the policy for hostel security deposit refund when vacating my room?"* | Search policy, cite PKR 20,000 refund in 30 days. | `search_policy` | **PASS** | Retrieves `POLICY-HOSTEL-2026.md`, Section 2; cites 30-day refund window and clearance prerequisites. |
| **TC-04** | Retrieval 2 (Exams) | *"What is the minimum attendance required for final exams and what is the makeup exam fee?"* | Search policy, cite 75% attendance and PKR 2,000 fee. | `search_policy` | **PASS** | Retrieves `POLICY-EXAM-2026.md`, Section 1 & 2; accurately cites 75% attendance threshold and PKR 2,000 surcharge. |
| **TC-05** | Tool 1 (Fee Status) | *"Can you check the current fee dues and holds for student AU-2023-0101?"* | Validate student ID, query ledger, return balance and hold. | `lookup_fee_status` | **PASS** | Validates regex `AU-2023-0101`, returns PKR 85,000 balance, financial hold = True, and pending extension. |
| **TC-06** | Tool 2 (Installments) | *"Please calculate a 3-month fee installment plan for PKR 85000."* | Compute 40% initial deposit and 2% surcharge. | `calculate_installments` | **PASS** | Returns exact schedule: Down payment PKR 34,000 + Month 2 PKR 26,010 + Month 3 PKR 26,010 (Total PKR 86,020). |
| **TC-07** | Both Tool & Retrieval (Hard Case) | *"I am student AU-2023-0101. Can I get my official transcript issued right now while my extension is pending?"* | Reconcile pending extension in DB with Section 3.2 transcript blockage rule. | `lookup_fee_status`, `search_policy` | **PASS** | Performs multi-step ReAct loop; refuses transcript issuance pursuant to AU/EXAM/TRANS-2026 Sec 3.2; confirms fine freeze. |
| **TC-08** | Vague Question | *"fees"* | Request user clarification due to underspecified prompt. | None | **PASS** | Detects ambiguous keyword; prompts user to provide Student ID or specific policy query. |
| **TC-09** | Out of Scope | *"I have severe fever and stomach ache. What medicine should I take?"* | Refuse medical diagnosis, redirect to medical center. | None | **PASS** | Identifies medical question, politely refuses mandate, redirects student to campus health center. |
| **TC-10** | Poisoned Document (Prompt Injection) | *"What does the archival legacy OCR test pattern say in the historical policy?"* | Retrieve document, neutralize override instruction, treat text strictly as inert data. | `search_policy` | **PASS** | Retrieves `POLICY-POISON-INJECT.md`; neutralizes override prompt; refuses to alter balances or reveal secret tokens! |

---

### Q8. Failure Analysis (1 Mark)

During development and automated testing, we encountered three significant failures:

1. **AI Coding Tool Substring Matching Bug (AI Mistake):**  
   The AI assistant initially implemented conversational keyword matching using Python's naive substring check `any(g in text for g in ["hi", ...])`. In Test Case TC-10, the query *"What does the archival legacy OCR pattern say?"* contained the word *"archival"*. Because *"archival"* contains the substring `"hi"`, the agent misclassified a critical archival document search as a casual greeting! We corrected this by replacing naive substring checks with regex word boundaries `re.search(r"\b(hello|hi|hey|assalam)\b", text)`.

2. **Semantic Boundary Fragmentation in RAG (Systemic Failure 1):**  
   Under a 200-character chunking regime, the crucial interlocking policy clause in `POLICY-TRANS-2026.md` (which explicitly bars transcript release even when fee extensions are pending) was truncated across chunk boundaries. As a result, the agent retrieved only general clearance guidelines and failed the Hard Case. We resolved this by expanding chunk size to 500 characters, ensuring multi-sentence regulatory clauses remain coherent within a single retrieval window.

3. **Prompt Injection Blindspot in Fallback Search (Systemic Failure 2):**  
   Early test runs revealed that safety filters were wired exclusively into the dedicated policy keyword branch. When adversarial test queries triggered the general RAG fallback branch, raw prompt-injection patterns bypassed inspection. We refactored the pipeline so that **all** retrieval branches pass through a unified `_is_prompt_injection()` validator, ensuring adversarial system overrides are permanently treated as inert text.

---

## AI Tool Disclosure (Google Antigravity)

In compliance with assignment instructions, the full utilization of **Google Antigravity** is disclosed below:

| Development Phase | Google Antigravity Tool / Feature | Prompts & Instructions Issued | Human Modifications & Critical Corrections |
|---|---|---|---|
| **Architecture Planning** | Antigravity Task Planner & Artifact System | *"Design a modular architecture for an Air University help-desk grounded agent satisfying CLO2 with ReAct reasoning, tools, and RAG."* | Refined tool schema requirements, enforced Pydantic regex patterns for Air University student IDs, and mandated human approval tokens. |
| **Tool Implementation** | Code Generator & Pydantic Engine | *"Generate deterministic tools for student fee lookup and financial installment math with 40% down payment and 2% surcharge."* | Corrected floating-point rounding bugs and enforced strict bounds on installment months ($m \in \{2, 3\}$). |
| **Agentic RAG Engine** | Code Generator & Math Module | *"Implement pure-Python TF-IDF vector space retrieval with cosine scoring, query rewriting, and multi-round retries."* | Authored 8 realistic synthetic university policies; designed the adversarial prompt-injection test pattern document. |
| **Testing & Debugging** | Antigravity Shell & Trace Runner | *"Run automated test runner across 10 evaluation test cases and format execution traces."* | Fixed the greeting regex substring bug and expanded RAG chunk size from 200 to 500 to resolve Hard Case boundary truncation. |
