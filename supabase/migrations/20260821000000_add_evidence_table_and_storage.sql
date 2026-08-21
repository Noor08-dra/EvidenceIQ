-- ==============================================================================
-- ScamShield Evidence Table + Private Storage Policies
-- Migration: 20260821000000_add_evidence_table_and_storage.sql
-- ==============================================================================

-- 1) Evidence metadata table
CREATE TABLE IF NOT EXISTS public.evidence (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    case_id UUID NOT NULL REFERENCES public.cases(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    original_filename TEXT NOT NULL,
    storage_path TEXT NOT NULL,
    file_type TEXT NOT NULL,
    file_size BIGINT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_evidence_case_id ON public.evidence(case_id);
CREATE INDEX IF NOT EXISTS idx_evidence_user_id ON public.evidence(user_id);
CREATE INDEX IF NOT EXISTS idx_evidence_case_user ON public.evidence(case_id, user_id);
CREATE INDEX IF NOT EXISTS idx_evidence_created_at ON public.evidence(created_at DESC);

-- 2) Row Level Security
ALTER TABLE public.evidence ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "Users can view own evidence" ON public.evidence;
CREATE POLICY "Users can view own evidence"
    ON public.evidence
    FOR SELECT
    USING (
        auth.uid() = user_id
        AND EXISTS (
            SELECT 1
            FROM public.cases c
            WHERE c.id = evidence.case_id
              AND c.user_id = auth.uid()
        )
    );

DROP POLICY IF EXISTS "Users can insert own evidence" ON public.evidence;
CREATE POLICY "Users can insert own evidence"
    ON public.evidence
    FOR INSERT
    WITH CHECK (
        auth.uid() = user_id
        AND EXISTS (
            SELECT 1
            FROM public.cases c
            WHERE c.id = evidence.case_id
              AND c.user_id = auth.uid()
        )
    );

DROP POLICY IF EXISTS "Users can update own evidence" ON public.evidence;
CREATE POLICY "Users can update own evidence"
    ON public.evidence
    FOR UPDATE
    USING (
        auth.uid() = user_id
        AND EXISTS (
            SELECT 1
            FROM public.cases c
            WHERE c.id = evidence.case_id
              AND c.user_id = auth.uid()
        )
    )
    WITH CHECK (
        auth.uid() = user_id
        AND EXISTS (
            SELECT 1
            FROM public.cases c
            WHERE c.id = evidence.case_id
              AND c.user_id = auth.uid()
        )
    );

DROP POLICY IF EXISTS "Users can delete own evidence" ON public.evidence;
CREATE POLICY "Users can delete own evidence"
    ON public.evidence
    FOR DELETE
    USING (
        auth.uid() = user_id
        AND EXISTS (
            SELECT 1
            FROM public.cases c
            WHERE c.id = evidence.case_id
              AND c.user_id = auth.uid()
        )
    );

DROP TRIGGER IF EXISTS trigger_evidence_updated_at ON public.evidence;
CREATE TRIGGER trigger_evidence_updated_at
    BEFORE UPDATE ON public.evidence
    FOR EACH ROW
    EXECUTE FUNCTION public.set_updated_at();

-- 3) Private storage bucket for evidence files
INSERT INTO storage.buckets (id, name, public)
VALUES ('evidence', 'evidence', false)
ON CONFLICT (id) DO UPDATE
SET public = EXCLUDED.public;


DROP POLICY IF EXISTS "Users can view own evidence objects" ON storage.objects;
CREATE POLICY "Users can view own evidence objects"
    ON storage.objects
    FOR SELECT
    TO authenticated
    USING (
        bucket_id = 'evidence'
        AND (storage.foldername(name))[1] = auth.uid()::text
    );

DROP POLICY IF EXISTS "Users can upload own evidence objects" ON storage.objects;
CREATE POLICY "Users can upload own evidence objects"
    ON storage.objects
    FOR INSERT
    TO authenticated
    WITH CHECK (
        bucket_id = 'evidence'
        AND (storage.foldername(name))[1] = auth.uid()::text
    );

DROP POLICY IF EXISTS "Users can update own evidence objects" ON storage.objects;
CREATE POLICY "Users can update own evidence objects"
    ON storage.objects
    FOR UPDATE
    TO authenticated
    USING (
        bucket_id = 'evidence'
        AND (storage.foldername(name))[1] = auth.uid()::text
    )
    WITH CHECK (
        bucket_id = 'evidence'
        AND (storage.foldername(name))[1] = auth.uid()::text
    );

DROP POLICY IF EXISTS "Users can delete own evidence objects" ON storage.objects;
CREATE POLICY "Users can delete own evidence objects"
    ON storage.objects
    FOR DELETE
    TO authenticated
    USING (
        bucket_id = 'evidence'
        AND (storage.foldername(name))[1] = auth.uid()::text
    );
