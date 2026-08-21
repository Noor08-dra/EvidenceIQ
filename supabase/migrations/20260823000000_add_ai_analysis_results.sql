-- ============================================================================== 
-- ScamShield AI Analysis Results
-- Migration: 20260823000000_add_ai_analysis_results.sql
-- ============================================================================== 

CREATE TABLE IF NOT EXISTS public.ai_analysis_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    evidence_id UUID NOT NULL REFERENCES public.evidence(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    summary TEXT NOT NULL,
    entities JSONB NOT NULL DEFAULT '[]'::jsonb,
    events JSONB NOT NULL DEFAULT '[]'::jsonb,
    scam_indicators JSONB NOT NULL DEFAULT '[]'::jsonb,
    risk_level TEXT NOT NULL CHECK (risk_level IN ('low', 'medium', 'high', 'critical', 'unknown')),
    confidence DOUBLE PRECISION NOT NULL CHECK (confidence >= 0 AND confidence <= 1),
    provider TEXT NOT NULL DEFAULT 'gemini',
    analyzed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_ai_analysis_results_evidence_id ON public.ai_analysis_results(evidence_id);
CREATE INDEX IF NOT EXISTS idx_ai_analysis_results_user_id ON public.ai_analysis_results(user_id);
CREATE INDEX IF NOT EXISTS idx_ai_analysis_results_analyzed_at ON public.ai_analysis_results(analyzed_at DESC);

ALTER TABLE public.ai_analysis_results ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "Users can view own AI analysis results" ON public.ai_analysis_results;
CREATE POLICY "Users can view own AI analysis results"
    ON public.ai_analysis_results
    FOR SELECT
    USING (
        auth.uid() = user_id
        AND EXISTS (
            SELECT 1 FROM public.evidence e
            WHERE e.id = ai_analysis_results.evidence_id
              AND e.user_id = auth.uid()
        )
    );

DROP POLICY IF EXISTS "Users can insert own AI analysis results" ON public.ai_analysis_results;
CREATE POLICY "Users can insert own AI analysis results"
    ON public.ai_analysis_results
    FOR INSERT
    WITH CHECK (
        auth.uid() = user_id
        AND EXISTS (
            SELECT 1 FROM public.evidence e
            WHERE e.id = ai_analysis_results.evidence_id
              AND e.user_id = auth.uid()
        )
    );
