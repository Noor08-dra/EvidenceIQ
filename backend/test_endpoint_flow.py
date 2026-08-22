"""Simulate the exact endpoint flow to identify the bug."""
import asyncio
import sys
from pathlib import Path

backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

# Import in the same order as the endpoint
from app.services.evidence_processing_service import EvidenceProcessingService
from app.services.gemini_ai_service import GeminiAIService
from app.services.ai_analysis_persistence_service import AIAnalysisPersistenceService
from app.schemas.ai_analysis import AIAnalysisInput

# Create module-level singletons just like the endpoint does
print("Creating module-level service instances...")
evidence_processing_service = EvidenceProcessingService()
gemini_ai_service = GeminiAIService()
ai_analysis_persistence_service = AIAnalysisPersistenceService()
print("Services created successfully")
print()

async def simulate_endpoint():
    """Simulate the exact endpoint flow without auth."""
    evidence_id = "cfe30607-c617-4a05-98a0-21f67d793444"
    
    print("=== Simulating Endpoint Flow ===")
    print(f"Evidence ID: {evidence_id}")
    print()
    
    # Since we don't have auth tokens, we'll manually create the analysis input
    # based on what we know worked in the diagnostic
    print("Step 1: Creating AIAnalysisInput (skipping DB lookup)...")
    analysis_input = AIAnalysisInput(
        evidence_id=evidence_id,
        filename="test_message.txt",
        file_type="txt",
        extracted_text="This is a test scam message. Send payment urgently or your account will be closed. Contact us at scammer@example.com.",
        normalized_metadata={"char_count": 120},
        extraction_status="success",
        extraction_method="text_decode",
    )
    print(f"  Created: evidence_id={analysis_input.evidence_id}")
    print()
    
    print("Step 2: Calling gemini_ai_service.analyze()...")
    print(f"  Using module-level singleton: {id(gemini_ai_service)}")
    print(f"  API key configured: {bool(gemini_ai_service.api_key)}")
    print(f"  Client initialized: {gemini_ai_service._client is not None}")
    print()
    
    try:
        result = await gemini_ai_service.analyze(analysis_input)
        print(f"  SUCCESS!")
        print(f"  Provider: {result.provider}")
        print(f"  Risk level: {result.risk_level}")
        print(f"  Confidence: {result.confidence}")
        print()
        return result
    except Exception as e:
        print(f"  FAILED: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    result = asyncio.run(simulate_endpoint())
    if result:
        print("=== Test PASSED ===")
    else:
        print("=== Test FAILED ===")
