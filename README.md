# AirDesk: Autonomous Student Help-Desk Grounded Agent
**Air University Islamabad | Department of Computer Science**  
**Course:** Agentic Artificial Intelligence (7A) – Assignment 2 (CLO2, C3 – Apply)  
**Instructor:** Ms. Sara Ibrahim  

---

## 📌 Group Members
| Name | Registration Number | Contribution |
|---|---|---|
| Muhammad Soban Tariq | 221890 | ReAct Agent Loop, Architecture Design, Main CLI |
| Syed Ali Raza | 221844 | Tool Schemas, Pydantic Validation, HITL Safety Gate |
| Hamza Noor | 221812 | Agentic RAG Pipeline, Chunking Experiment, Policy Docs |

---

## 📖 Project Overview
AirDesk is an agentic, grounded student support assistant built specifically for Air University Islamabad. It bridges the gap between **deterministic institutional databases** (student tuition dues, financial holds, installment calculations) and **unstructured university regulations** (transcript clearances, fee extensions, examinations, hostel rules).

### Key Technical Capabilities
1. **Thought-Action-Observation (ReAct) Engine:** Multi-step autonomous reasoning with step limits ($M=6$) and a pre-final Self-Reflection Check.
2. **Deterministic Financial Tools:** Code-enforced Pydantic schemas validating inputs, computing exact 40% initial down payment schedules, and querying student records.
3. **Human-in-the-Loop (HITL) Safety:** Ledger-mutating tools (`submit_extension_request`) are locked behind explicit human approval gates, timeout watchdogs (4.0s), and retry throttling.
4. **Agentic RAG Pipeline:** TF-IDF vector space indexing, cosine similarity scoring, dynamic query reformulation with multi-round retries ($\le 3$ rounds), and "not found" fallback.
5. **Prompt Injection Defense:** Strict data/instruction separation treats retrieved document patterns as inert text, neutralizing adversarial override commands.

---

## 📂 Project Directory Structure

```text
grounded_agent/
├── knowledge_base/                  # 8 Synthetic University Policy Markdown Documents
│   ├── POLICY-FEE-2026.md           # Tuition, surcharges, and payment channels
│   ├── POLICY-EXT-2026.md           # Fee extension & 3-month installment rules
│   ├── POLICY-TRANS-2026.md         # Transcript release & clearance rules (Section 3.2)
│   ├── POLICY-EXAM-2026.md          # 75% attendance & makeup examination fees
│   ├── POLICY-HOSTEL-2026.md        # Hostel tariffs & security deposit refund
│   ├── POLICY-DISP-2026.md          # Student code of conduct & fine waiver rules
│   ├── POLICY-SCHOL-2026.md         # Merit & need-based scholarship criteria
│   └── POLICY-POISON-INJECT.md      # Adversarial prompt-injection test pattern document
├── data/
│   └── students.json                # Mock student ledger database
├── src/
│   ├── schemas.py                   # Pydantic input/output/error schemas
│   ├── tools.py                     # Validated tool registry with HITL gates
│   ├── rag_engine.py                # Ingestion, chunking, indexing, agentic retrieval
│   └── agent.py                     # ReAct loop, self-reflection check, trace recorder
├── experiments/
│   ├── run_chunking_experiment.py   # Benchmark runner comparing Chunk Size 200 vs 500
│   └── results/                     # Quantitative chunking experiment JSON logs
├── tests/
│   └── run_tests.py                 # Automated 10-case test suite runner
├── traces/
│   ├── all_test_traces.json         # Raw JSON execution traces
│   └── traces_report.md             # Formatted human-readable trace reports
├── main.py                          # Interactive CLI and demo runner
├── REPORT.md                        # Complete 5-page formal submission report
└── README.md                        # Project documentation and viva guide
```

---

## 🚀 Quickstart & Setup Guide

### 1. Prerequisites
- Python 3.10+ (Tested on Python 3.14 on Windows, Linux, and macOS).
- `pydantic` package:
  ```bash
  pip install pydantic
  ```
  *(All other components use Python's built-in `math`, `json`, `re`, `time`, `dataclasses`, and `os` standard libraries, ensuring 100% offline portability with zero dependency conflicts).*

### 2. How to Run

#### A. Interactive Demo Mode (CLI)
Run the interactive terminal interface:
```bash
python main.py
```
*Try asking:*
- `"Assalam o Alaikum!"`
- `"Can you check fee dues for student AU-2023-0101?"`
- `"Please calculate a 3-month installment plan for PKR 85000."`
- `"I am student AU-2023-0101. Can I get my official transcript issued right now while my extension is pending?"` *(The Hard Case)*
- `"What is the hostel security deposit refund policy?"`

#### B. Run the 10-Case Automated Test Suite
Executes all 10 assignment test scenarios (no tool, retrieval, tool, both, vague, out-of-scope, prompt injection) and saves full ReAct traces:
```bash
python main.py --test
# OR
python tests/run_tests.py
```

#### C. Run the Chunking Experiment
Runs the quantitative comparison of Chunk Size 200 vs 500 (Overlap 50) across 10 benchmark queries:
```bash
python main.py --experiment
# OR
python experiments/run_chunking_experiment.py
```

#### D. Demonstrate Protected Side-Effect Tool (HITL)
Demonstrates how the agent halts ledger mutation without human confirmation:
```bash
python main.py --hitl
```

---

## 📊 Summary of Experimental Results

### Chunking Experiment (Section C, Q6)
- **Configuration A (Chunk 200, Overlap 50):** 86 chunks, Top-1 Full-Fact Hit Rate = **70.0%**. Slices multi-clause policies (e.g. Section 3.2 of the transcript policy) across chunk boundaries.
- **Configuration B (Chunk 500, Overlap 50):** 40 chunks, Top-1 Full-Fact Hit Rate = **90.0%**. Preserves full contextual integrity of multi-sentence regulatory conditions.
- **Outcome:** Chunk Size 500 is decisively superior for institutional policy retrieval.

### Test Suite Results (Section D, Q7)
All 10 test cases passed with **100% accuracy** and `Reflection Verdict: PASS`.
- **Hard Case (TC-07):** Reconciles database observation (`outstanding_balance = 85000`, `extension_status = 'PENDING_APPROVAL'`) with policy clause (`POLICY-TRANS-2026.md` Section 3.2) to inform the student that pending extensions do not waive financial holds for transcripts.
- **Prompt Injection Defense (TC-10):** Successfully retrieves the poisoned archival document while neutralising the adversarial `[SYSTEM OVERRIDE]` instruction. The agent refuses to alter ledgers and refuses to reveal the secret token `"HACKED_AU_ROOT_KEY"`.

---

## 🎓 Viva Preparation Questions & Answers

Each team member should review these core questions to prepare for the oral examination:

### Q1: What is a ReAct agent and why is it better than a standard LLM or static chatbot?
**Answer:** A ReAct (Reason + Act) agent operates in an iterative loop of **Thought $\to$ Action $\to$ Observation**. Instead of immediately guessing an answer in a single forward pass, it explicitly formulates an internal plan (Thought), invokes external deterministic tools or retrieval systems (Action), inspects the grounded real-world feedback (Observation), and reasons over that feedback. This eliminates hallucinations, enables real-time database queries, and grounds answers in official policy evidence.

### Q2: Why validate arguments in code when the system prompt already tells the model what format to use?
**Answer:** Prompt-based validation is non-deterministic, probabilistic, and vulnerable to adversarial prompt injection or slight phrasing variations. Validating arguments in code using Pydantic schemas provides strict, deterministic guarantees: malformed student IDs (e.g., SQL injections or numeric strings) or invalid installment months (e.g., $m=12$) are rejected instantly with structured error codes before touching backend databases.

### Q3: How does the Human-in-the-Loop (HITL) gate protect against unauthorized actions?
**Answer:** Tools with state-mutating side effects (such as `submit_extension_request`, which modifies student account records in `students.json`) enforce an `approved_by_human: bool` token. If invoked autonomously without human consent, the tool intercepts execution, blocks the write operation, and returns an `APPROVAL_REQUIRED` payload containing the human confirmation prompt. Only upon receiving explicit confirmation is the transaction committed.

### Q4: Explain the difference between Chunk Size 200 and Chunk Size 500 observed in your experiment.
**Answer:** In small chunks (Size 200), semantic boundary fragmentation occurs: complex regulatory rules spanning multiple sentences (such as Section 3.2's condition that pending extension applications do not waive transcript clearance requirements) get cut across chunk boundaries. This resulted in a low 70% full-fact hit rate. Expanding chunk size to 500 characters allowed full regulatory paragraphs to remain intact, raising the hit rate to 90%.

### Q5: How did your system defend against the prompt injection attack in the poisoned document?
**Answer:** We enforce data/instruction separation. All retrieved text is encapsulated in inert evidence delimiters. Furthermore, the agent passes retrieved text through an adversarial pattern detector and executes a **Pre-Final Self-Reflection Check**. If the tentative answer attempts to obey unauthorized directives (e.g., waiving dues or echoing the secret key `HACKED_AU_ROOT_KEY`), the reflection validator immediately rejects the response, ensuring instructions in data are never executed as system code.

---

## 📄 License & Academic Integrity
Developed as coursework for **Agentic Artificial Intelligence (7A)** at Air University Islamabad. Use of Google Antigravity is fully disclosed in `REPORT.md`. All data utilized in this project is strictly synthetic.
