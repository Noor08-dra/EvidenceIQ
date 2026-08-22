-- ============================================================================== 
-- ScamShield Case Analysis Results Table
-- Migration: 20260824000000_add_case_analysis_results.sql
-- 
-- This table stores comprehensive AI-generated analysis of all evidence
-- belonging to a case. Unlike single-evidence analysis, case-level analysis
-- identifies cross-evidence relationships, timelines, and patterns.
-- ============================================================================== 

CREATE TABLE IF NOT EXISTS public.case_analysis_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    case_id UUID NOT NULL REFERENCES public.cases(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    
    -- High-level assessment
    summary TEXT NOT NULL,
    scam_type TEXT NOT NULL DEFAULT 'unknown',
    confidence NUMERIC(3, 2) NOT NULL CHECK (confidence >= 0 AND confidence <= 1),
    
    -- Financial impact (stored as JSONB for structured financial_loss object)
    financial_loss JSONB,
    
    -- Structured arrays (all stored as JSONB for complex nested objects)
    entities JSONB NOT NULL DEFAULT '[]'::jsonb,
    timeline JSONB NOT NULL DEFAULT '[]'::jsonb,
    key_findings JSONB NOT NULL DEFAULT '[]'::jsonb,
    evidence_correlations JSONB NOT NULL DEFAULT '[]'::jsonb,
    suspicious_indicators JSONB NOT NULL DEFAULT '[]'::jsonb,
    recommendations JSONB NOT NULL DEFAULT '[]'::jsonb,
    
    -- Metadata
    provider TEXT NOT NULL DEFAULT 'gemini',
    evidence_analyzed INTEGER NOT NULL DEFAULT 0,
    evidence_failed INTEGER NOT NULL DEFAULT 0,
    analyzed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Indexes for efficient queries
CREATE INDEX IF NOT EXISTS idx_case_analysis_case_id ON public.case_analysis_results(case_id);
CREATE INDEX IF NOT EXISTS idx_case_analysis_user_id ON public.case_analysis_results(user_id);
CREATE INDEX IF NOT EXISTS idx_case_analysis_analyzed_at ON public.case_analysis_results(analyzed_at DESC);
CREATE INDEX IF NOT EXISTS idx_case_analysis_scam_type ON public.case_analysis_results(scam_type);

-- Composite index for efficient case + user lookups with ordering
CREATE INDEX IF NOT EXISTS idx_case_analysis_case_user_analyzed 
    ON public.case_analysis_results(case_id, user_id, analyzed_at DESC);

-- Enable Row Level Security
ALTER TABLE public.case_analysis_results ENABLE ROW LEVEL SECURITY;

-- RLS Policy: Users can only view case analysis results for cases they own
DROP POLICY IF EXISTS "Users can view own case analysis results" ON public.case_analysis_results;
CREATE POLICY "Users can view own case analysis results"
    ON public.case_analysis_results
    FOR SELECT
    USING (
        auth.uid() = user_id
        AND EXISTS (
            SELECT 1
            FROM public.cases c
            WHERE c.id = case_analysis_results.case_id
              AND c.user_id = auth.uid()
        )
    );

-- RLS Policy: Users can only insert case analysis results for cases they own
DROP POLICY IF EXISTS "Users can insert own case analysis results" ON public.case_analysis_results;
CREATE POLICY "Users can insert own case analysis results"
    ON public.case_analysis_results
    FOR INSERT
    WITH CHECK (
        auth.uid() = user_id
        AND EXISTS (
            SELECT 1
            FROM public.cases c
            WHERE c.id = case_analysis_results.case_id
              AND c.user_id = auth.uid()
        )
    );

-- RLS Policy: Users can update only their own case analysis results
DROP POLICY IF EXISTS "Users can update own case analysis results" ON public.case_analysis_results;
CREATE POLICY "Users can update own case analysis results"
    ON public.case_analysis_results
    FOR UPDATE
    USING (
        auth.uid() = user_id
        AND EXISTS (
            SELECT 1
            FROM public.cases c
            WHERE c.id = case_analysis_results.case_id
              AND c.user_id = auth.uid()
        )
    )
    WITH CHECK (
        auth.uid() = user_id
        AND EXISTS (
            SELECT 1
            FROM public.cases c
            WHERE c.id = case_analysis_results.case_id
              AND c.user_id = auth.uid()
        )
    );

-- RLS Policy: Users can delete only their own case analysis results
DROP POLICY IF EXISTS "Users can delete own case analysis results" ON public.case_analysis_results;
CREATE POLICY "Users can delete own case analysis results"
    ON public.case_analysis_results
    FOR DELETE
    USING (
        auth.uid() = user_id
        AND EXISTS (
            SELECT 1
            FROM public.cases c
            WHERE c.id = case_analysis_results.case_id
              AND c.user_id = auth.uid()
        )
    );

-- ==============================================================================
-- Comments for documentation
-- ==============================================================================

COMMENT ON TABLE public.case_analysis_results IS 
'Stores comprehensive AI analysis of all evidence belonging to a case, including cross-evidence relationships and timelines.';

COMMENT ON COLUMN public.case_analysis_results.entities IS 
'JSONB array of CaseEntity objects with provenance (supporting_evidence filenames)';

COMMENT ON COLUMN public.case_analysis_results.timeline IS 
'JSONB array of CaseEvent objects with timestamps and supporting_evidence';

COMMENT ON COLUMN public.case_analysis_results.evidence_correlations IS 
'JSONB array of EvidenceCorrelation objects showing relationships between multiple evidence files';

COMMENT ON COLUMN public.case_analysis_results.financial_loss IS 
'JSONB object representing FinancialLoss with amount, currency, description, confidence, and supporting_evidence';
