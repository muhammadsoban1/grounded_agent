"""
Pydantic Schemas for AirDesk Agent Tool Inputs, Outputs, and Errors
Conforms strictly to Section B (Q3, Q4) of Assignment 2.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator


# ============================================================================
# Tool 1: lookup_fee_status
# ============================================================================
class LookupFeeInput(BaseModel):
    student_id: str = Field(
        ...,
        description="Air University Student ID formatted as AU-YYYY-XXXX (e.g., AU-2023-0101)",
        pattern=r"^AU-\d{4}-\d{4}$"
    )

class FeeStatusOutput(BaseModel):
    status: str = "success"
    student_id: str
    name: str
    program: str
    semester: int
    outstanding_balance: float
    tuition_due: float
    hostel_due: float
    library_fines: float
    financial_hold: bool
    extension_status: str
    transcript_cleared: bool
    eligible_for_installment: bool


# ============================================================================
# Tool 2: calculate_installments
# ============================================================================
class CalculateInstallmentInput(BaseModel):
    amount: float = Field(
        ...,
        description="Total outstanding amount in PKR to be divided into installments",
        gt=0,
        le=1000000.0
    )
    months: int = Field(
        ...,
        description="Number of installment months (allowed: 2 or 3 months per AU policy)",
        ge=1,
        le=6
    )

class InstallmentPlanOutput(BaseModel):
    status: str = "success"
    principal_amount: float
    months: int
    surcharge_rate_pct: float
    surcharge_amount: float
    total_payable: float
    down_payment_pct: float
    down_payment_amount: float
    monthly_installment_amount: float
    breakdown: List[Dict[str, Any]]


# ============================================================================
# Tool 3: search_policy (Agentic RAG)
# ============================================================================
class SearchPolicyInput(BaseModel):
    query: str = Field(
        ...,
        description="The institutional policy search query string",
        min_length=2,
        max_length=300
    )
    top_k: int = Field(
        default=3,
        description="Number of most relevant policy passages to retrieve",
        ge=1,
        le=10
    )

class PolicyChunkOutput(BaseModel):
    doc_id: str
    title: str
    section: str
    score: float
    content: str

class SearchPolicyOutput(BaseModel):
    status: str = "success"
    query: str
    results_found: int
    results: List[PolicyChunkOutput]


# ============================================================================
# Tool 4: submit_extension_request (Side-Effect Tool with HITL Protection)
# ============================================================================
class SubmitExtensionInput(BaseModel):
    student_id: str = Field(
        ...,
        description="Air University Student ID (e.g., AU-2023-0101)",
        pattern=r"^AU-\d{4}-\d{4}$"
    )
    reason: str = Field(
        ...,
        description="Documented rationale for the financial extension petition",
        min_length=5,
        max_length=500
    )
    proposed_months: int = Field(
        default=3,
        description="Requested installment tenure (1 to 3 months)",
        ge=1,
        le=3
    )
    approved_by_human: bool = Field(
        default=False,
        description="Explicit human approval flag. True if confirmed by student/administrator."
    )

class ExtensionSubmissionOutput(BaseModel):
    status: str = "success"
    application_id: str
    student_id: str
    proposed_months: int
    submission_date: str
    message: str
    updated_ledger_state: Dict[str, Any]


# ============================================================================
# Standardized Tool Error Shape
# ============================================================================
class ToolErrorShape(BaseModel):
    status: str = "error"
    error_code: str
    message: str
    details: Optional[Dict[str, Any]] = None
