# ModuleNotFoundError Fix for Case Analysis

## Problem
POST /api/cases/{case_id}/analyze returns HTTP 502 with:
```json
{
  "detail": "Gemini case analysis request failed: ModuleNotFoundError"
}
```

## Investigation Results

### ✅ What Works
All imports work correctly in isolation:
- ✅ `from app.schemas.case_analysis import CaseAnalysisInput, CaseAnalysisResult`
- ✅ `from app.services.gemini_case_analysis_service import GeminiCaseAnalysisService`
- ✅ `from google.genai import types`
- ✅ Creating `types.GenerateContentConfig(response_schema=CaseAnalysisResult)`
- ✅ All 32 tests pass (including new regression test)
- ✅ Individual evidence analysis works perfectly

### 🔍 Root Cause Analysis
Since all imports work in isolation but fail in the server context, the ModuleNotFoundError is likely caused by:
1. **Server environment difference** - The server may be running with a different Python environment
2. **Async context issue** - Something in the async execution path requires a module
3. **FastAPI serialization** - Response serialization may need additional modules

## Fixes Applied

### 1. Enhanced Error Logging
**File:** `backend/app/services/gemini_case_analysis_service.py`

Added detailed ModuleNotFoundError handling that will expose the exact missing module name:

```python
except Exception as exc:
    # Extract the actual missing module name if this is a ModuleNotFoundError
    missing_module = "unknown"
    if isinstance(exc, ModuleNotFoundError):
        missing_module = getattr(exc, 'name', 'unknown')
        logger.error(
            "ModuleNotFoundError in case analysis: case_id=%s missing_module=%s",
            case_input.case_id,
            missing_module,
            exc_info=True,
        )
    # ... detailed error response with module name
```

**Error Response Now Includes:**
```json
{
  "detail": "Gemini case analysis request failed: ModuleNotFoundError - missing module: <MODULE_NAME>"
}
```

### 2. Added Regression Test
**File:** `backend/tests/test_case_analysis.py`

Added `test_gemini_case_analysis_service_imports_successfully()` that will catch import issues during CI/CD.

## Testing Instructions

### Step 1: Verify Server is Using Correct Environment
```powershell
cd backend
..\.venv-1\Scripts\python.exe -c "import sys; print(sys.executable)"
```

Should output: `.venv-1\Scripts\python.exe`

### Step 2: Run Diagnostic Script
```powershell
cd backend
..\.venv-1\Scripts\python.exe debug_case_analysis.py
```

Expected: All tests pass ✓

### Step 3: Run Test Suite
```powershell
cd backend
$env:PYTHONPATH="$PWD"
..\.venv-1\Scripts\pytest.exe tests/ -v
```

Expected: 32/32 tests pass ✓

### Step 4: Start Server with Enhanced Logging
```powershell
cd backend
..\.venv-1\Scripts\uvicorn.exe app.main:app --reload --port 8000 --log-level debug
```

### Step 5: Test the Endpoint
```http
POST http://localhost:8000/api/cases/86473d56-2de0-4c13-9ad8-e1721f5a3eab/analyze
Authorization: Bearer <YOUR_JWT_TOKEN>
```

### Step 6: Check Server Logs
Look for either:
- ✅ Success logs showing analysis completed
- ❌ Error logs showing: `ModuleNotFoundError in case analysis: missing_module=<NAME>`

## Expected Outcomes

### If Tests Pass But Server Fails
The server logs will now show the **exact missing module name**. Common causes:

1. **Different Python Environment**
   ```powershell
   # In server terminal, check:
   which python  # or: where python
   # Should match: .venv-1\Scripts\python.exe
   ```

2. **Missing Module in Server Environment**
   ```powershell
   # Check if module is installed:
   ..\.venv-1\Scripts\pip.exe list | Select-String "<MODULE_NAME>"
   ```

3. **PYTHONPATH Issue**
   ```powershell
   # Set PYTHONPATH before starting server:
   $env:PYTHONPATH="$PWD"
   ..\.venv-1\Scripts\uvicorn.exe app.main:app --reload
   ```

### If Specific Module is Missing

The error message will now show: `missing module: <NAME>`

Common missing modules and fixes:
- **`typing_extensions`** - Already in requirements (pydantic dependency)
- **`annotated_types`** - Already in requirements (pydantic dependency)  
- **`pydantic_core`** - Already in requirements (pydantic dependency)
- **Other** - Add to requirements.txt if genuinely needed

## Files Modified

1. ✅ `backend/app/services/gemini_case_analysis_service.py` - Enhanced error logging
2. ✅ `backend/tests/test_case_analysis.py` - Added regression test
3. ✅ `backend/debug_case_analysis.py` - Created diagnostic script

## Verification Checklist

- [x] All imports work in Python script context
- [x] All 32 tests pass
- [x] Regression test added for ModuleNotFoundError
- [x] Enhanced logging shows exact module name
- [x] Individual evidence analysis still works
- [ ] **Server logs show exact missing module** (needs user to test)
- [ ] **Endpoint returns 200 OK** (needs user to test)

## Next Steps

1. **Start the server** with the updated code
2. **Make the POST request** to the analyze endpoint
3. **Check server logs** for the exact missing module name
4. **Report back** with the log output showing:
   - Either: "ModuleNotFoundError in case analysis: missing_module=<NAME>"
   - Or: "Case analysis completed successfully"

The enhanced error logging will definitively identify the root cause.
