-- ============================================================================== 
-- ScamShield Evidence Processing Results Table
-- Migration: 20260822000000_add_evidence_processing_results.sql
-- ============================================================================== 

CREATE TABLE IF NOT EXISTS public.evidence_processing_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    evidence_id UUID NOT NULL REFERENCES public.evidence(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    extraction_method TEXT NOT NULL DEFAULT 'unknown',
    extraction_status TEXT NOT NULL DEFAULT 'pending',
    extracted_text TEXT NOT NULL DEFAULT '',
    normalized_metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    error_message TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_processing_results_evidence_id ON public.evidence_processing_results(evidence_id);
CREATE INDEX IF NOT EXISTS idx_processing_results_user_id ON public.evidence_processing_results(user_id);
CREATE INDEX IF NOT EXISTS idx_processing_results_created_at ON public.evidence_processing_results(created_at DESC);

ALTER TABLE public.evidence_processing_results ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "Users can view own processing results" ON public.evidence_processing_results;
CREATE POLICY "Users can view own processing results"
    ON public.evidence_processing_results
    FOR SELECT
    USING (
        auth.uid() = user_id
        AND EXISTS (
            SELECT 1
            FROM public.evidence e
            WHERE e.id = evidence_processing_results.evidence_id
              AND e.user_id = auth.uid()
        )
    );

DROP POLICY IF EXISTS "Users can insert own processing results" ON public.evidence_processing_results;
CREATE POLICY "Users can insert own processing results"
    ON public.evidence_processing_results
    FOR INSERT
    WITH CHECK (
        auth.uid() = user_id
        AND EXISTS (
            SELECT 1
            FROM public.evidence e
            WHERE e.id = evidence_processing_results.evidence_id
              AND e.user_id = auth.uid()
        )
    );
