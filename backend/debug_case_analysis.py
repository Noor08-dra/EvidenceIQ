"""Debug script to identify the exact ModuleNotFoundError in case analysis."""
import asyncio
import sys
import traceback
from pathlib import Path

backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

print("="  * 80)
print("CASE ANALYSIS DEBUGGING")
print("=" * 80)
print()

# Test 1: Import all required modules
print("Test 1: Importing modules...")
try:
    from app.schemas.case_analysis import CaseAnalysisInput, CaseAnalysisResult
    from app.schemas.evidence_processing import EvidenceProcessingResult
    from app.services.gemini_case_analysis_service import GeminiCaseAnalysisService
    print("✓ All imports successful")
except Exception as e:
    print(f"✗ Import failed: {type(e).__name__}: {e}")
    traceback.print_exc()
    sys.exit(1)

print()

# Test 2: Create processing results and case input
print("Test 2: Creating case analysis input...")
try:
    processing_results = [
        EvidenceProcessingResult(
            evidence_id="evidence-1",
            filename="test.txt",
            file_type="txt",
            extracted_text="Test scam content. Send payment to account 12345.",
            extraction_method="text_decode",
            extraction_status="success",
            normalized_metadata={"char_count": 54},
        ),
    ]
    
    case_input = CaseAnalysisInput.from_case_and_processing_results(
        case_id="test-case",
        case_title="Test Case",
        case_description="Test",
        processing_results=processing_results,
    )
    print(f"✓ Case input created: {case_input.total_evidence_count} evidence")
except Exception as e:
    print(f"✗ Failed: {type(e).__name__}: {e}")
    traceback.print_exc()
    sys.exit(1)

print()

# Test 3: Instantiate the service
print("Test 3: Instantiating GeminiCaseAnalysisService...")
try:
    service = GeminiCaseAnalysisService()
    print(f"✓ Service instantiated")
    print(f"  API key configured: {bool(service.api_key)}")
    print(f"  Model: {service.model}")
except Exception as e:
    print(f"✗ Failed: {type(e).__name__}: {e}")
    traceback.print_exc()
    sys.exit(1)

print()

# Test 4: Try to build the prompt
print("Test 4: Building prompt...")
try:
    prompt = service._prompt(case_input)
    print(f"✓ Prompt built successfully")
    print(f"  Prompt length: {len(prompt)} characters")
except Exception as e:
    print(f"✗ Failed: {type(e).__name__}: {e}")
    traceback.print_exc()
    sys.exit(1)

print()

# Test 5: Try to import google.genai.types
print("Test 5: Importing google.genai.types...")
try:
    from google.genai import types
    print(f"✓ google.genai.types imported")
    print(f"  Has GenerateContentConfig: {hasattr(types, 'GenerateContentConfig')}")
except Exception as e:
    print(f"✗ Failed: {type(e).__name__}: {e}")
    if isinstance(e, ModuleNotFoundError):
        print(f"  Missing module: {e.name}")
    traceback.print_exc()
    sys.exit(1)

print()

# Test 6: Try to create GenerateContentConfig with CaseAnalysisResult
print("Test 6: Creating GenerateContentConfig with CaseAnalysisResult schema...")
try:
    from google.genai import types
    
    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=CaseAnalysisResult,
        temperature=0.1,
    )
    print(f"✓ Config created successfully")
    print(f"  Config type: {type(config)}")
except Exception as e:
    print(f"✗ Failed: {type(e).__name__}: {e}")
    if isinstance(e, ModuleNotFoundError):
        print(f"  Missing module: {e.name}")
    traceback.print_exc()
    sys.exit(1)

print()

# Test 7: Try to call get_client (without actually calling Gemini API)
print("Test 7: Testing _get_client method...")
try:
    # This will fail with 503 if no API key, but that's expected
    # We just want to see if there's a ModuleNotFoundError
    try:
        client = service._get_client()
        print(f"✓ Client initialized")
    except Exception as inner_exc:
        if "not configured" in str(inner_exc):
            print(f"✓ Client initialization works (API key check passed)")
        else:
            raise
except Exception as e:
    print(f"✗ Failed: {type(e).__name__}: {e}")
    if isinstance(e, ModuleNotFoundError):
        print(f"  Missing module: {e.name}")
    traceback.print_exc()
    sys.exit(1)

print()
print("="  * 80)
print("✓ ALL TESTS PASSED - No ModuleNotFoundError detected in isolation")
print("="  * 80)
print()
print("If the endpoint still fails with ModuleNotFoundError, the issue is:")
print("1. Environment difference between script and server")
print("2. FastAPI/Uvicorn loading context issue")  
print("3. Async context issue")
