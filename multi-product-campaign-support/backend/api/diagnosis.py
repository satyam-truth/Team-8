"""Diagnosis API endpoints."""
from fastapi import APIRouter, HTTPException

from backend.models.schemas import (
    SignalPackage,
    DiagnosisResult,
)
from backend.services.diagnosis_engine import diagnosis_engine

router = APIRouter()


@router.post("/diagnosis", response_model=DiagnosisResult)
async def create_diagnosis(signals: SignalPackage):
    """
    Create a diagnosis from a signal package.
    """
    try:
        diagnosis = await diagnosis_engine.analyze(signals)
        return diagnosis
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Diagnosis failed: {str(e)}")


@router.get("/diagnosis/{case_id}")
async def get_diagnosis(case_id: str):
    """Get diagnosis for a case."""
    # In production, fetch from database
    raise HTTPException(status_code=404, detail="Diagnosis storage not implemented")