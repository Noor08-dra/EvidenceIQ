"""Diagnostic script to test Gemini integration with real evidence."""
import asyncio
import sys
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.services.gemini_ai_service import GeminiAIService
from app.services.evidence_processing_service import EvidenceProcessingService
from app.schemas.ai_analysis import AIAnalysisInput
from app.utils.config import settings

# Real evidence ID from the bug report
EVIDENCE_ID = "cfe30607-c617-4a05-98a0-21f67d793444"


async def main():
    print("=== Gemini Diagnostic ===")
    print(f"API Key configured: {bool(settings.GEMINI_API_KEY)}")
    print(f"Model: {settings.GEMINI_MODEL}")
    print(f"Evidence ID: {EVIDENCE_ID}")
    print()

    # Create services (same as HTTP endpoint)
    evidence_processing_service = EvidenceProcessingService()
    gemini_ai_service = GeminiAIService()

    print("Step 1: Getting processing result...")
    try:
        # This requires user_id and access_token which we don't have in diagnostic
        # So let's skip this and manually create the input
        print("  Skipping - requires auth tokens")
    except Exception as e:
        print(f"  ERROR: {e}")
        return

    print("\nStep 2: Creating AIAnalysisInput manually...")
    try:
        # Create a minimal input based on what the bug report said worked
        analysis_input = AIAnalysisInput(
            evidence_id=EVIDENCE_ID,
            filename="test_message.txt",
            file_type="txt",
            extracted_text="This is a test message with some scam content. Send payment urgently to avoid account closure.",
            normalized_metadata={"char_count": 100},
            extraction_status="success",
            extraction_method="text_decode",
        )
        print(f"  Created input: evidence_id={analysis_input.evidence_id}")
        print(f"  Extracted text length: {len(analysis_input.extracted_text)}")
    except Exception as e:
        print(f"  ERROR: {e}")
        return

    print("\nStep 3: Calling Gemini AI service...")
    try:
        result = await gemini_ai_service.analyze(analysis_input)
        print(f"  SUCCESS!")
        print(f"  Provider: {result.provider}")
        print(f"  Risk level: {result.risk_level}")
        print(f"  Confidence: {result.confidence}")
        print(f"  Summary: {result.summary[:100]}...")
    except Exception as e:
        print(f"  ERROR: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return

    print("\n=== Diagnostic Complete ===")


if __name__ == "__main__":
    asyncio.run(main())
