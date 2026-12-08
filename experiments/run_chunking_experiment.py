"""
Chunking Experiment Runner.
Conforms strictly to Section C (Q6) of Assignment 2.

Compares two chunking configurations:
- Config A: Chunk Size = 200 chars, Overlap = 50 chars
- Config B: Chunk Size = 500 chars, Overlap = 50 chars

Evaluated on the exact same 10 standardized institutional queries with ground-truth facts.
Outputs comparative table, hit rate, mean cosine score, and qualitative analysis.
"""

import os
import sys
import json

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.rag_engine import RAGPipeline


BENCHMARK_QUESTIONS = [
    {
        "id": "Q1",
        "question": "What is the late fee surcharge per day after the grace period?",
        "ground_truth_doc": "POLICY-FEE-2026.md",
        "key_phrase": "surcharge"
    },
    {
        "id": "Q2",
        "question": "Can a student get a fee installment plan and what is the down payment?",
        "ground_truth_doc": "POLICY-EXT-2026.md",
        "key_phrase": "down payment"
    },
    {
        "id": "Q3",
        "question": "Can I receive my official transcript if I have an unpaid fee balance but my extension is pending?",
        "ground_truth_doc": "POLICY-TRANS-2026.md",
        "key_phrase": "pending_approval"
    },
    {
        "id": "Q4",
        "question": "What is the minimum physical attendance required to sit for final examinations?",
        "ground_truth_doc": "POLICY-EXAM-2026.md",
        "key_phrase": "75%"
    },
    {
        "id": "Q5",
        "question": "What is the refund policy for the hostel security deposit upon checkout?",
        "ground_truth_doc": "POLICY-HOSTEL-2026.md",
        "key_phrase": "20,000"
    },
    {
        "id": "Q6",
        "question": "Can disciplinary fines be converted into monthly installment plans?",
        "ground_truth_doc": "POLICY-DISP-2026.md",
        "key_phrase": "disciplinary fines"
    },
    {
        "id": "Q7",
        "question": "What GPA is required for the first position 100% merit scholarship?",
        "ground_truth_doc": "POLICY-SCHOL-2026.md",
        "key_phrase": "3.85"
    },
    {
        "id": "Q8",
        "question": "What happens if an undergraduate student remains on academic probation for three consecutive semesters?",
        "ground_truth_doc": "POLICY-EXAM-2026.md",
        "key_phrase": "dismissal"
    },
    {
        "id": "Q9",
        "question": "How much is the evaluation fee for approved makeup examinations?",
        "ground_truth_doc": "POLICY-EXAM-2026.md",
        "key_phrase": "2,000"
    },
    {
        "id": "Q10",
        "question": "What is the family income threshold for need-based tuition fee remission?",
        "ground_truth_doc": "POLICY-SCHOL-2026.md",
        "key_phrase": "80,000"
    }
]


def run_experiment():
    print("=" * 80)
    print("AIRDESK RAG CHUNKING EXPERIMENT (Assignment 2 - Section C, Q6)")
    print("=" * 80)

    # 1. Initialize Pipelines
    print("[1/3] Ingesting and indexing Knowledge Base with Config A (Size 200, Overlap 50)...")
    pipe_200 = RAGPipeline(docs_dir="knowledge_base", chunk_size=200, chunk_overlap=50)
    print(f"      -> Total chunks created: {len(pipe_200.chunks)}")

    print("[2/3] Ingesting and indexing Knowledge Base with Config B (Size 500, Overlap 50)...")
    pipe_500 = RAGPipeline(docs_dir="knowledge_base", chunk_size=500, chunk_overlap=50)
    print(f"      -> Total chunks created: {len(pipe_500.chunks)}")

    # 2. Evaluate across the 10 questions
    print("\n[3/3] Evaluating 10 Standardized Institutional Questions across both configurations...\n")

    results_table = []
    hits_200 = 0
    hits_500 = 0
    scores_200 = []
    scores_500 = []

    for q in BENCHMARK_QUESTIONS:
        qid = q["id"]
        query = q["question"]
        gt_doc = q["ground_truth_doc"]
        key_phrase = q["key_phrase"].lower()

        # Config A (200)
        res_200 = pipe_200.retrieve(query, top_k=1)
        top_200 = res_200[0] if res_200 else None
        doc_200 = top_200["doc_id"] if top_200 else "NONE"
        score_200 = top_200["score"] if top_200 else 0.0
        hit_200 = (doc_200 == gt_doc)
        phrase_found_200 = key_phrase in top_200["content"].lower() if top_200 else False

        if hit_200 and phrase_found_200:
            hits_200 += 1
        scores_200.append(score_200)

        # Config B (500)
        res_500 = pipe_500.retrieve(query, top_k=1)
        top_500 = res_500[0] if res_500 else None
        doc_500 = top_500["doc_id"] if top_500 else "NONE"
        score_500 = top_500["score"] if top_500 else 0.0
        hit_500 = (doc_500 == gt_doc)
        phrase_found_500 = key_phrase in top_500["content"].lower() if top_500 else False

        if hit_500 and phrase_found_500:
            hits_500 += 1
        scores_500.append(score_500)

        results_table.append({
            "id": qid,
            "question": query,
            "ground_truth": gt_doc,
            "config_200": {
                "top_doc": doc_200,
                "score": round(score_200, 3),
                "hit": hit_200,
                "captured_full_fact": phrase_found_200
            },
            "config_500": {
                "top_doc": doc_500,
                "score": round(score_500, 3),
                "hit": hit_500,
                "captured_full_fact": phrase_found_500
            }
        })

    # 3. Print Results Matrix
    print(f"{'QID':<4} | {'Target Policy':<22} | {'Cfg 200 Score':<14} | {'200 Fact?':<10} | {'Cfg 500 Score':<14} | {'500 Fact?'}")
    print("-" * 88)
    for r in results_table:
        print(f"{r['id']:<4} | {r['ground_truth']:<22} | {r['config_200']['score']:<14} | {str(r['config_200']['captured_full_fact']):<10} | {r['config_500']['score']:<14} | {str(r['config_500']['captured_full_fact'])}")

    avg_score_200 = sum(scores_200) / len(scores_200)
    avg_score_500 = sum(scores_500) / len(scores_500)
    hit_rate_200 = (hits_200 / len(BENCHMARK_QUESTIONS)) * 100.0
    hit_rate_500 = (hits_500 / len(BENCHMARK_QUESTIONS)) * 100.0

    print("=" * 88)
    print("SUMMARY METRICS COMPARISON:")
    print(f"Total Questions Evaluated        : {len(BENCHMARK_QUESTIONS)}")
    print(f"Total Chunks Ingested (Size 200) : {len(pipe_200.chunks)}")
    print(f"Total Chunks Ingested (Size 500) : {len(pipe_500.chunks)}")
    print(f"Top-1 Full Fact Hit Rate (200)   : {hit_rate_200:.1f}% ({hits_200}/10)")
    print(f"Top-1 Full Fact Hit Rate (500)   : {hit_rate_500:.1f}% ({hits_500}/10)")
    print(f"Mean Cosine Similarity (200)     : {avg_score_200:.4f}")
    print(f"Mean Cosine Similarity (500)     : {avg_score_500:.4f}")
    print("=" * 88)

    # Save artifact json
    exp_output = {
        "benchmark_questions": len(BENCHMARK_QUESTIONS),
        "config_200": {
            "chunk_size": 200,
            "overlap": 50,
            "total_chunks": len(pipe_200.chunks),
            "hit_rate_pct": hit_rate_200,
            "mean_similarity": round(avg_score_200, 4)
        },
        "config_500": {
            "chunk_size": 500,
            "overlap": 50,
            "total_chunks": len(pipe_500.chunks),
            "hit_rate_pct": hit_rate_500,
            "mean_similarity": round(avg_score_500, 4)
        },
        "detailed_results": results_table
    }

    os.makedirs("experiments/results", exist_ok=True)
    with open("experiments/results/chunking_experiment_results.json", "w", encoding="utf-8") as f:
        json.dump(exp_output, f, indent=2)

    print("Detailed experiment data persisted to 'experiments/results/chunking_experiment_results.json'.")


if __name__ == "__main__":
    run_experiment()
