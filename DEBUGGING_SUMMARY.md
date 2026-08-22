# Gemini Analysis Endpoint Bug Investigation

## Problem Statement

HTTP endpoint `POST /api/evidence/{evidence_id}/analyze` returns:
- **HTTP 502 Bad Gateway**
- **Error message**: "Gemini analysis request failed."

Evidence ID tested: `cfe30607-c617-4a05-98a0-21f67d793444`

## What Works

✓ All diagnostic tests pass (run `backend/run_full_diagnostic.py`)
✓ Gemini SDK is installed and functional
✓ API key is configured correctly
✓ Client initialization works
✓ Analysis logic works in isolation
✓ Pydantic schemas validate correctly

## Improvements Made

### 1. Enhanced Endpoint Logging (`backend/app/api/evidence.py`)

Added detailed step-by-step logging to the `/analyze` endpoint:
- Logs each processing step
- Captures full exception details with `exc_info=True`
- Shows evidence_id, user_id, and processing status

### 2. Improved Gemini Service Error Handling (`backend/app/services/gemini_ai_service.py`)

Enhanced exception logging:
- Added `exc_info=True` to log full tracebacks
- Added exception module to error log
- Changed error message from generic "Gemini analysis request failed." to include exception type: `"Gemini analysis request failed: {ExceptionType}"`

## Diagnosis

The Gemini integration works perfectly in isolation but fails in the HTTP endpoint context. This suggests the issue is **NOT** with Gemini itself, but with:

### Most Likely Causes (in order):

1. **Database Record Issue**
   - The processing result for evidence `cfe30607-c617-4a05-98a0-21f67d793444` might not exist
   - Or `extraction_status` might not be 'success'
   - Or `extracted_text` might be empty

2. **Authentication/Authorization**
   - The JWT token might be invalid or expired
   - RLS policies might be blocking access
   - User might not own the evidence

3. **FastAPI Context Issue**
   - Some async context incompatibility
   - Request lifecycle interfering with Gemini SDK

## Next Steps for Debugging

### Step 1: Run the Server with Logging

```bash
cd backend
uvicorn app.main:app --reload --port 8000 --log-level debug
```

### Step 2: Test the Endpoint

Make a POST request to:
```
POST http://localhost:8000/api/evidence/cfe30607-c617-4a05-98a0-21f67d793444/analyze
Authorization: Bearer YOUR_JWT_TOKEN
```

### Step 3: Check the Logs

Look for these log messages:
```
scamshield.api.evidence - analyze_evidence called: evidence_id=... user_id=...
scamshield.api.evidence - Step 1: Getting processing result...
scamshield.api.evidence - Step 2: Creating AIAnalysisInput...
scamshield.api.evidence - Step 3: Calling Gemini AI service...
scamshield.ai.gemini - Gemini analysis failed: evidence_id=... exception_type=... exception_module=...
```

The logs will now show:
- **Exact exception type** (e.g., `KeyError`, `ValidationError`, `HTTPException`)
- **Exception module** (e.g., `builtins`, `pydantic`, `fastapi`)
- **Full traceback** showing the exact line that failed

### Step 4: Verify Database Record

Check if the processing result exists:

```sql
SELECT 
    id,
    evidence_id,
    extraction_status,
    extraction_method,
    LENGTH(extracted_text) as text_length,
    error_message
FROM public.evidence_processing_results
WHERE evidence_id = 'cfe30607-c617-4a05-98a0-21f67d793444'
ORDER BY created_at DESC
LIMIT 1;
```

**Expected:**
- `extraction_status` = 'success'
- `text_length` > 0
- `error_message` = NULL

### Step 5: Verify Evidence Ownership

```sql
SELECT 
    e.id,
    e.user_id,
    e.original_filename,
    e.file_type
FROM public.evidence e
WHERE e.id = 'cfe30607-c617-4a05-98a0-21f67d793444';
```

Ensure the `user_id` matches the authenticated user making the request.

## Common Error Patterns

### Pattern 1: `extraction_status != 'success'`
**Symptom:** HTTP 422 (not 502)
**Cause:** Evidence processing failed or is still pending
**Fix:** Re-process the evidence via `POST /api/evidence/{id}/process`

### Pattern 2: Empty `extracted_text`
**Symptom:** HTTP 422 (not 502)  
**Cause:** File had no extractable text
**Fix:** Verify the source file contains text

### Pattern 3: Processing result not found
**Symptom:** HTTP 404
**Cause:** Evidence hasn't been processed yet
**Fix:** Call `POST /api/evidence/{id}/process` first

### Pattern 4: Evidence not found / access denied
**Symptom:** HTTP 404
**Cause:** Evidence doesn't exist or user doesn't own it
**Fix:** Verify evidence_id and user ownership

### Pattern 5: Pydantic validation error
**Symptom:** HTTP 502 with `ValidationError` in logs
**Cause:** Database record has unexpected data format
**Fix:** Check database schema matches Pydantic models

## Files Modified

1. `backend/app/api/evidence.py` - Enhanced `/analyze` endpoint logging
2. `backend/app/services/gemini_ai_service.py` - Improved error messages and logging

## Files Added

1. `backend/run_full_diagnostic.py` - Comprehensive diagnostic script
2. `backend/diagnose_gemini.py` - Simple Gemini test
3. `backend/test_endpoint_flow.py` - Endpoint flow simulation  
4. `backend/test_settings_load.py` - Settings validation
5. `DEBUGGING_SUMMARY.md` - This file

## Expected Outcome

After checking the server logs with the improved logging, you should see:
- The **exact exception type** causing the 502 error
- The **specific line** where it fails
- Whether it fails during:
  - Database retrieval (Step 1)
  - Input construction (Step 2)
  - Gemini analysis (Step 3)
  - Result persistence (Step 4)

The enhanced error message will now show: `"Gemini analysis request failed: {ExceptionType}"` instead of the generic message, making it immediately clear what type of error occurred.
