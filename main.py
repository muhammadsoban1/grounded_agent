"""
AirDesk Grounded Agent Interactive CLI and Demo Application.
Air University Islamabad - Department of Computer Science
Course: Agentic Artificial Intelligence (7A) - Assignment 2

Usage:
    python main.py               # Interactive Chat Mode
    python main.py --test        # Run 10 Test Cases with full traces
    python main.py --experiment  # Run Chunking Experiment (Size 200 vs 500)
    python main.py --hitl        # Demonstrate Protected Side-Effect Tool with Human Approval
"""

import sys
import os
import argparse
import json

from src.tools import ToolRegistry
from src.rag_engine import RAGPipeline
from src.agent import AirDeskAgent


def print_banner():
    print("""
================================================================================
    AIRDESK: AUTONOMOUS GROUNDED HELP-DESK AGENT
    Air University Islamabad | Dept of Computer Science | Agentic AI (7A)
================================================================================
    Features:
    [1] ReAct Reasoning Engine (Thought -> Action -> Observation)
    [2] Agentic RAG Pipeline (Query Rewriting, Citations, 'Not Found' Fallback)
    [3] Validated Tools (Pydantic Schemas, Financial Math, Hard Case Reasoning)
    [4] Human-in-the-Loop Protection (Side-Effect Gating & Timeout Watchdogs)
    [5] Prompt Injection Defense (Archival Policy Test Pattern Neutralization)
================================================================================
""")


def run_hitl_demo():
    print("\n[DEMO] Demonstrating Protected Side-Effect Tool: submit_extension_request")
    print("-" * 75)
    rag = RAGPipeline(docs_dir="knowledge_base", chunk_size=500)
    tools = ToolRegistry(data_path="data/students.json", rag_engine=rag)

    student_id = "AU-2024-0419"
    reason = "Medical emergency in immediate family requiring hospital expenditure"
    months = 3

    print(f"Attempt 1: Autonomous Agent attempts to submit fee extension without approval...")
    res1 = tools.submit_extension_request(
        student_id=student_id,
        reason=reason,
        proposed_months=months,
        approved_by_human=False
    )
    print(f"Outcome: {json.dumps(res1, indent=2)}")

    print("\nAction was intercepted and halted by the Safety Gate!")
    print(f"Prompt to Administrator / Human: {res1['details']['prompt_to_human']}")

    print("\nAttempt 2: Administrator reviews details and issues cryptographic/manual approval...")
    res2 = tools.submit_extension_request(
        student_id=student_id,
        reason=reason,
        proposed_months=months,
        approved_by_human=True
    )
    print(f"Outcome: {json.dumps(res2, indent=2)}")
    print("\n[SUCCESS] Protected side effect executed safely under human governance.")


def interactive_mode():
    print_banner()
    print("Initializing AirDesk Agent and Knowledge Base Index...")
    rag = RAGPipeline(docs_dir="knowledge_base", chunk_size=500, chunk_overlap=50)
    tools = ToolRegistry(data_path="data/students.json", rag_engine=rag)
    agent = AirDeskAgent(tool_registry=tools, rag_pipeline=rag, max_steps=6)
    print("System Ready! Type your query below, or 'exit' to quit.\n")

    while True:
        try:
            query = input("Student / User > ").strip()
            if not query:
                continue
            if query.lower() in ["exit", "quit", "q"]:
                print("Exiting AirDesk. Goodbye!")
                break

            print("\n[AirDesk Reasoning Engine Activated...]")
            trace = agent.run(query)

            # Display ReAct Steps
            for s in trace.steps:
                print(f"  Step {s['step_number']}:")
                print(f"    Thought    : {s['thought']}")
                print(f"    Action     : {json.dumps(s['action'])}")
                obs_summary = json.dumps(s['observation'])
                if len(obs_summary) > 120:
                    obs_summary = obs_summary[:120] + "..."
                print(f"    Observation: {obs_summary}")

            ref = trace.reflection
            print(f"  [Pre-Final Reflection Check: {ref['verdict']} | Grounded: {ref['grounding_verified']} | Citations: {ref['citations_present']}]")

            print("\nAirDesk Grounded Response:")
            print("-" * 60)
            print(trace.final_answer)
            print("-" * 60 + "\n")

        except KeyboardInterrupt:
            print("\nSession terminated.")
            break


def main():
    parser = argparse.ArgumentParser(description="AirDesk Grounded Agent CLI")
    parser.add_argument("--test", action="store_true", help="Run 10 standardized test cases")
    parser.add_argument("--experiment", action="store_true", help="Run chunking experiment")
    parser.add_argument("--hitl", action="store_true", help="Run Human-in-the-Loop side effect demo")

    args = parser.parse_args()

    if args.test:
        from tests.run_tests import run_all_tests
        run_all_tests()
    elif args.experiment:
        from experiments.run_chunking_experiment import run_experiment
        run_experiment()
    elif args.hitl:
        run_hitl_demo()
    else:
        interactive_mode()


if __name__ == "__main__":
    main()
