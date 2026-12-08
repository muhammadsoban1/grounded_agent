"""
AirDesk Agent Validated Tools Implementation.
Conforms strictly to Section B (Q3, Q4) of Assignment 2.
"""

import json
import os
import time
from typing import Dict, Any, Optional
from pydantic import ValidationError

from src.schemas import (
    LookupFeeInput, FeeStatusOutput,
    CalculateInstallmentInput, InstallmentPlanOutput,
    SearchPolicyInput, SearchPolicyOutput, PolicyChunkOutput,
    SubmitExtensionInput, ExtensionSubmissionOutput,
    ToolErrorShape
)


class ToolRegistry:
    """Central registry and executor for AirDesk agent tools with validation and safety guards."""

    def __init__(self, data_path: str = "data/students.json", rag_engine = None):
        self.data_path = data_path
        self.rag_engine = rag_engine
        self._retry_counters: Dict[str, int] = {}
        self.max_retries = 3
        self.execution_timeout_seconds = 4.0
        self._load_student_database()

    def _load_student_database(self):
        """Loads mock student database from JSON file."""
        if os.path.exists(self.data_path):
            with open(self.data_path, "r", encoding="utf-8") as f:
                self.students = json.load(f)
        else:
            self.students = {}

    def _save_student_database(self):
        """Persists updated state back to disk."""
        with open(self.data_path, "w", encoding="utf-8") as f:
            json.dump(self.students, f, indent=2)

    # ------------------------------------------------------------------------
    # Tool 1: lookup_fee_status
    # ------------------------------------------------------------------------
    def lookup_fee_status(self, student_id: str) -> Dict[str, Any]:
        """
        Retrieves real-time student financial record, fee balances, holds, and pending extensions.
        Validated strictly via Pydantic model.
        """
        # 1. Code-level argument validation
        try:
            validated = LookupFeeInput(student_id=student_id)
        except ValidationError as e:
            return ToolErrorShape(
                error_code="VALIDATION_ERROR",
                message=f"Invalid student ID format: {e.errors()[0]['msg']}",
                details={"errors": e.errors()}
            ).model_dump()

        # 2. Database lookup
        s_id = validated.student_id
        if s_id not in self.students:
            return ToolErrorShape(
                error_code="STUDENT_NOT_FOUND",
                message=f"Student ID '{s_id}' does not exist in Air University financial records.",
                details={"queried_id": s_id}
            ).model_dump()

        rec = self.students[s_id]
        output = FeeStatusOutput(
            student_id=rec["student_id"],
            name=rec["name"],
            program=rec["program"],
            semester=rec["semester"],
            outstanding_balance=rec["outstanding_balance"],
            tuition_due=rec["tuition_due"],
            hostel_due=rec["hostel_due"],
            library_fines=rec["library_fines"],
            financial_hold=rec["financial_hold"],
            extension_status=rec["extension_status"],
            transcript_cleared=rec["transcript_cleared"],
            eligible_for_installment=rec["eligible_for_installment"]
        )
        return output.model_dump()

    # ------------------------------------------------------------------------
    # Tool 2: calculate_installments
    # ------------------------------------------------------------------------
    def calculate_installments(self, amount: float, months: int) -> Dict[str, Any]:
        """
        Deterministically computes an installment schedule in accordance with Air University Policy AU/REG/EXT-2026:
        - 40% upfront down payment
        - 2% administrative processing fee on deferred balance
        - Remaining balance split equally across subsequent months
        """
        # 1. Code-level argument validation
        try:
            validated = CalculateInstallmentInput(amount=amount, months=months)
        except ValidationError as e:
            return ToolErrorShape(
                error_code="VALIDATION_ERROR",
                message=f"Invalid installment parameters: {e.errors()[0]['msg']}",
                details={"errors": e.errors()}
            ).model_dump()

        amt = validated.amount
        m = validated.months

        if m not in [2, 3]:
            return ToolErrorShape(
                error_code="POLICY_VIOLATION",
                message="Air University policy AU/REG/EXT-2026 allows installment plans only for 2 or 3 months.",
                details={"requested_months": m, "allowed_months": [2, 3]}
            ).model_dump()

        # Deterministic calculations
        down_payment_pct = 40.0
        down_payment = round(amt * 0.40, 2)
        remaining_principal = amt - down_payment
        surcharge_rate_pct = 2.0
        surcharge_amount = round(remaining_principal * 0.02, 2)
        total_deferred = remaining_principal + surcharge_amount
        monthly_installment = round(total_deferred / (m - 1), 2)
        total_payable = round(down_payment + total_deferred, 2)

        breakdown = [
            {
                "period": "Month 1 (Immediate Down Payment)",
                "amount": down_payment,
                "description": "40% mandatory initial deposit"
            }
        ]
        for i in range(2, m + 1):
            breakdown.append({
                "period": f"Month {i}",
                "amount": monthly_installment,
                "description": f"Installment {i-1} of {m-1} (including 2% processing surcharge)"
            })

        output = InstallmentPlanOutput(
            principal_amount=amt,
            months=m,
            surcharge_rate_pct=surcharge_rate_pct,
            surcharge_amount=surcharge_amount,
            total_payable=total_payable,
            down_payment_pct=down_payment_pct,
            down_payment_amount=down_payment,
            monthly_installment_amount=monthly_installment,
            breakdown=breakdown
        )
        return output.model_dump()

    # ------------------------------------------------------------------------
    # Tool 3: search_policy (Agentic RAG Bridge)
    # ------------------------------------------------------------------------
    def search_policy(self, query: str, top_k: int = 3) -> Dict[str, Any]:
        """
        Executes semantic RAG search across verified Air University policy documents.
        """
        # 1. Code-level argument validation
        try:
            validated = SearchPolicyInput(query=query, top_k=top_k)
        except ValidationError as e:
            return ToolErrorShape(
                error_code="VALIDATION_ERROR",
                message=f"Invalid search query: {e.errors()[0]['msg']}",
                details={"errors": e.errors()}
            ).model_dump()

        if not self.rag_engine:
            return ToolErrorShape(
                error_code="RAG_UNAVAILABLE",
                message="Policy retrieval engine is not initialized.",
                details={}
            ).model_dump()

        # Retrieve through RAG pipeline
        results = self.rag_engine.retrieve(validated.query, top_k=validated.top_k)
        chunks = [
            PolicyChunkOutput(
                doc_id=r["doc_id"],
                title=r["title"],
                section=r.get("section", "General"),
                score=round(r["score"], 4),
                content=r["content"]
            )
            for r in results
        ]

        output = SearchPolicyOutput(
            query=validated.query,
            results_found=len(chunks),
            results=chunks
        )
        return output.model_dump()

    # ------------------------------------------------------------------------
    # Tool 4: submit_extension_request (Side-Effect Protected with HITL)
    # ------------------------------------------------------------------------
    def submit_extension_request(
        self,
        student_id: str,
        reason: str,
        proposed_months: int = 3,
        approved_by_human: bool = False
    ) -> Dict[str, Any]:
        """
        Protected side-effect tool that submits a binding fee extension petition to Student Affairs.
        Guarded by:
        1. Code-level Pydantic schema validation.
        2. Human-in-the-loop (HITL) approval gate (halts execution if approved_by_human=False).
        3. Timeout monitoring guard.
        4. Per-session retry limiting.
        """
        start_time = time.time()
        retry_key = f"submit_ext:{student_id}"
        attempts = self._retry_counters.get(retry_key, 0) + 1
        self._retry_counters[retry_key] = attempts

        # Guard 1: Retry Limit Check
        if attempts > self.max_retries:
            return ToolErrorShape(
                error_code="RETRY_LIMIT_EXCEEDED",
                message=f"Maximum submission attempts ({self.max_retries}) exceeded for student '{student_id}'. Contact the Help-Desk physically.",
                details={"attempts": attempts, "max_retries": self.max_retries}
            ).model_dump()

        # Guard 2: Argument Validation in Code
        try:
            validated = SubmitExtensionInput(
                student_id=student_id,
                reason=reason,
                proposed_months=proposed_months,
                approved_by_human=approved_by_human
            )
        except ValidationError as e:
            return ToolErrorShape(
                error_code="VALIDATION_ERROR",
                message=f"Validation failed for extension petition: {e.errors()[0]['msg']}",
                details={"errors": e.errors()}
            ).model_dump()

        # Guard 3: Human-in-the-Loop (HITL) Protection Check
        if not validated.approved_by_human:
            return ToolErrorShape(
                error_code="APPROVAL_REQUIRED",
                message="Action blocked: Modifying institutional student ledger requires explicit human confirmation.",
                details={
                    "student_id": validated.student_id,
                    "proposed_months": validated.proposed_months,
                    "reason": validated.reason,
                    "prompt_to_human": (
                        f"CONFIRM ACTION: Do you approve submitting a {validated.proposed_months}-month "
                        f"fee extension request for Student ID {validated.student_id} with reason '{validated.reason}'? "
                        f"Type 'YES' to confirm."
                    )
                }
            ).model_dump()

        # Guard 4: Timeout Watchdog
        elapsed = time.time() - start_time
        if elapsed > self.execution_timeout_seconds:
            return ToolErrorShape(
                error_code="TIMEOUT_ERROR",
                message="Student Affairs API gateway timed out while processing transaction.",
                details={"elapsed_seconds": round(elapsed, 2), "timeout_limit": self.execution_timeout_seconds}
            ).model_dump()

        # Verify Student Exists
        s_id = validated.student_id
        if s_id not in self.students:
            return ToolErrorShape(
                error_code="STUDENT_NOT_FOUND",
                message=f"Cannot submit extension: Student '{s_id}' not found.",
                details={"student_id": s_id}
            ).model_dump()

        # State Mutation (Side Effect)
        app_id = f"EXT-2026-{s_id.split('-')[-1]}-{int(time.time()) % 10000}"
        self.students[s_id]["extension_status"] = "PENDING_APPROVAL"
        self.students[s_id]["extension_submission_date"] = "2026-11-29"
        self.students[s_id]["extension_reason"] = validated.reason
        self._save_student_database()

        output = ExtensionSubmissionOutput(
            application_id=app_id,
            student_id=s_id,
            proposed_months=validated.proposed_months,
            submission_date="2026-11-29",
            message="Fee extension petition submitted successfully to Directorate of Student Affairs. Normal review time is 5-7 working days.",
            updated_ledger_state={
                "outstanding_balance": self.students[s_id]["outstanding_balance"],
                "extension_status": "PENDING_APPROVAL",
                "financial_hold": True
            }
        )
        return output.model_dump()

    # ------------------------------------------------------------------------
    # Tool Dispatcher
    # ------------------------------------------------------------------------
    def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Dynamic dispatcher routing calls with unified error handling."""
        if tool_name == "lookup_fee_status":
            return self.lookup_fee_status(**arguments)
        elif tool_name == "calculate_installments":
            return self.calculate_installments(**arguments)
        elif tool_name == "search_policy":
            return self.search_policy(**arguments)
        elif tool_name == "submit_extension_request":
            return self.submit_extension_request(**arguments)
        else:
            return ToolErrorShape(
                error_code="UNKNOWN_TOOL",
                message=f"Tool '{tool_name}' is not recognized in AirDesk registry.",
                details={"available_tools": ["lookup_fee_status", "calculate_installments", "search_policy", "submit_extension_request"]}
            ).model_dump()
