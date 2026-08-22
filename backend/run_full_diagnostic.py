"""
Comprehensive diagnostic for the Gemini analysis endpoint issue.

This script tests all components in isolation and combined to identify
where the HTTP 502 error is originating.
"""
import asyncio
import sys
from pathlib import Path

backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

print("=" * 80)
print("GEMINI ANALYSIS ENDPOINT DIAGNOSTIC")
print("=" * 80)
print()

# Test 1: Configuration
print("TEST 1: Configuration Loading")
print("-" * 80)
try:
    from app.utils.config import settings
    print(f"✓ Settings loaded successfully")
    print(f"  - GEMINI_API_KEY configured: {bool(settings.GEMINI_API_KEY)}")
    print(f"  - GEMINI_API_KEY length: {len(settings.GEMINI_API_KEY) if settings.GEMINI_API_KEY else 0}")
    print(f"  - GEMINI_MODEL: {settings.GEMINI_MODEL}")
    print(f"  - Supabase configured: {settings.is_supabase_configured}")
    if not settings.GEMINI_API_KEY:
        print("✗ GEMINI_API_KEY is not set!")
        sys.exit(1)
except Exception as e:
    print(f"✗ Configuration loading failed: {e}")
    sys.exit(1)
print()

# Test 2: SDK Import
print("TEST 2: Google Gemini SDK")
print("-" * 80)
try:
    from google import genai
    from google.genai import types
    print(f"✓ google-genai imported successfully")
    print(f"  - Version: {genai.__version__}")
    print(f"  - Client class available: {hasattr(genai, 'Client')}")
    print(f"  - GenerateContentConfig available: {hasattr(types, 'GenerateContentConfig')}")
except Exception as e:
    print(f"✗ SDK import failed: {e}")
    sys.exit(1)
print()

# Test 3: Client Initialization
print("TEST 3: Gemini Client Initialization")
print("-" * 80)
try:
    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    print(f"✓ Gemini client initialized successfully")
    print(f"  - Client type: {type(client)}")
    print(f"  - Has aio attribute: {hasattr(client, 'aio')}")
    if hasattr(client, 'aio'):
        print(f"  - Has aio.models: {hasattr(client.aio, 'models')}")
except Exception as e:
    print(f"✗ Client initialization failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
print()

# Test 4: Schema Validation
print("TEST 4: Pydantic Schema")
print("-" * 80)
try:
    from app.schemas.ai_analysis import AIAnalysisInput, AIAnalysisResult
    from app.schemas.evidence_processing import EvidenceProcessingResult
    
    # Create test objects
    proc_result = EvidenceProcessingResult(
        evidence_id="test-id",
        filename="test.txt",
        file_type="txt",
        extracted_text="Test scam content.",
        extraction_method="text_decode",
        extraction_status="success",
        normalized_metadata={"test": "data"}
    )
    analysis_input = AIAnalysisInput.from_processing_result(proc_result)
    
    print(f"✓ Schema validation passed")
    print(f"  - EvidenceProcessingResult: OK")
    print(f"  - AIAnalysisInput: OK")
    print(f"  - AIAnalysisResult: OK")
except Exception as e:
    print(f"✗ Schema validation failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
print()

# Test 5: Service Instantiation
print("TEST 5: Service Instantiation")
print("-" * 80)
try:
    from app.services.gemini_ai_service import GeminiAIService
    
    service = GeminiAIService()
    print(f"✓ GeminiAIService instantiated")
    print(f"  - API key configured: {bool(service.api_key)}")
    print(f"  - Model: {service.model}")
    print(f"  - Client pre-initialized: {service._client is not None}")
except Exception as e:
    print(f"✗ Service instantiation failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
print()

# Test 6: Actual Gemini Analysis
print("TEST 6: Gemini Analysis (Real API Call)")
print("-" * 80)
async def test_analysis():
    try:
        analysis_input = AIAnalysisInput(
            evidence_id="diagnostic-test",
            filename="test.txt",
            file_type="txt",
            extracted_text="URGENT: Send payment immediately to secure your account. Contact support@scammer.com with reference number 12345. Your account will be suspended if payment is not received within 24 hours.",
            extraction_method="text_decode",
            extraction_status="success",
            normalized_metadata={"char_count": 150}
        )
        
        result = await service.analyze(analysis_input)
        
        print(f"✓ Gemini analysis completed successfully")
        print(f"  - Provider: {result.provider}")
        print(f"  - Risk level: {result.risk_level}")
        print(f"  - Confidence: {result.confidence}")
        print(f"  - Summary length: {len(result.summary)}")
        print(f"  - Entities found: {len(result.entities)}")
        print(f"  - Events found: {len(result.events)}")
        print(f"  - Scam indicators: {len(result.scam_indicators)}")
        return True
    except Exception as e:
        print(f"✗ Gemini analysis failed: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False

success = asyncio.run(test_analysis())
print()

# Final Summary
print("=" * 80)
if success:
    print("✓ ALL TESTS PASSED")
    print()
    print("Diagnosis: The Gemini integration works correctly in isolation.")
    print("If the HTTP endpoint still fails, the issue is likely:")
    print("  1. Authentication/authorization in the HTTP context")
    print("  2. Database record retrieval for the specific evidence")
    print("  3. FastAPI request lifecycle interference")
    print()
    print("Next steps:")
    print("  1. Check the server logs when making the HTTP request")
    print("  2. Verify the evidence processing result exists in the database")
    print("  3. Ensure extraction_status='success' for the evidence")
else:
    print("✗ DIAGNOSTIC FAILED")
    print()
    print("The Gemini integration has a fundamental issue.")
    print("Review the error messages above to identify the problem.")
print("=" * 80)
