import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { caseService } from '../services/api';

export default function Timeline() {
  const { id } = useParams();
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    async function loadAnalysis() {
      try {
        setLoading(true);
        setError('');
        const data = await caseService.getAnalysis(id);
        setAnalysis(data);
      } catch (err) {
        console.error('Failed to load case analysis:', err);
        if (err.status === 404) {
          setError('No analysis available yet. Please analyze the case first.');
        } else if (err.status === 401 || err.status === 403) {
          setError('Access denied. You do not have permission to view this analysis.');
        } else {
          setError(err.message || 'Failed to load timeline data.');
        }
      } finally {
        setLoading(false);
      }
    }

    loadAnalysis();
  }, [id]);

  const formatTimestamp = (timestamp) => {
    if (!timestamp) return 'Time unknown';
    const date = new Date(timestamp);
    return date.toLocaleString('en-GB', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      hour12: true,
    });
  };

  if (loading) {
    return (
      <div className="text-center py-5">
        <div className="spinner-border text-info mb-3" role="status">
          <span className="visually-hidden">Loading timeline...</span>
        </div>
        <p className="text-secondary small">Loading timeline data...</p>
      </div>
    );
  }

  const events = analysis?.analysis?.timeline || [];

  return (
    <div>
      {/* Top Header */}
      <div className="d-flex flex-column flex-md-row justify-content-between align-items-md-center gap-3 mb-4">
        <div>
          <div className="d-flex align-items-center gap-2 mb-1">
            <Link to={`/cases/${id}`} className="text-secondary text-decoration-none small">
              <i className="bi bi-arrow-left me-1"></i> Back to Case Details
            </Link>
            <span className="text-secondary">•</span>
            <span className="badge bg-dark border border-secondary text-secondary font-mono small">{id}</span>
          </div>
          <h2 className="fw-bold text-white mb-0">Reconstructed Incident Timeline</h2>
        </div>

        <div className="d-flex gap-2">
          <Link to={`/cases/${id}/analysis`} className="btn btn-info text-dark fw-semibold">
            <i className="bi bi-cpu me-1"></i> View Full Analysis
          </Link>
        </div>
      </div>

      {/* Error State */}
      {error && (
        <div className="card shield-card p-4 text-center mb-4">
          <div className="fs-1 text-warning mb-3">
            <i className="bi bi-exclamation-triangle"></i>
          </div>
          <h5 className="text-white mb-2">Timeline Not Available</h5>
          <p className="text-secondary mb-3">{error}</p>
          <Link to={`/cases/${id}/analysis`} className="btn btn-info text-dark fw-semibold align-self-center">
            <i className="bi bi-cpu me-1"></i> Analyze Case
          </Link>
        </div>
      )}

      {/* Timeline Container */}
      {!error && (
        <div className="card shield-card p-4 p-md-5">
          <div className="mb-4">
            <h5 className="text-white mb-1">Chronological Sequence of Events</h5>
            <p className="text-secondary small">
              Timeline automatically compiled from analyzed evidence artifacts, message logs, and transaction timestamps.
            </p>
            {analysis?.analysis?.evidence_analyzed > 0 && (
              <p className="text-info small mb-0">
                <i className="bi bi-check-circle me-1"></i>
                Based on analysis of {analysis.analysis.evidence_analyzed} evidence file(s)
              </p>
            )}
          </div>

          {events.length === 0 ? (
            <div className="text-center py-5">
              <div className="fs-2 text-secondary mb-3">
                <i className="bi bi-clock-history"></i>
              </div>
              <p className="text-secondary">No timeline events identified in the analysis.</p>
            </div>
          ) : (
            <div className="timeline-container">
              {events.map((evt, idx) => (
                <div key={`evt-${idx}`} className="timeline-stem mb-4 pb-2">
                  <div className="timeline-dot"></div>
                  <div className="card shield-card p-3 ms-2">
                    <div className="d-flex flex-wrap justify-content-between align-items-start gap-2 mb-2">
                      <div>
                        <span className="badge bg-dark border border-info border-opacity-25 text-info font-mono small me-2">
                          <i className="bi bi-calendar3 me-1"></i> 
                          {formatTimestamp(evt.timestamp)}
                        </span>
                        {evt.event_type && (
                          <span className="badge bg-secondary bg-opacity-25 text-light me-2">
                            <i className="bi bi-chat-square-dots me-1"></i> {evt.event_type}
                          </span>
                        )}
                      </div>
                      {evt.actors && evt.actors.length > 0 && (
                        <span className="text-secondary small font-mono">
                          <i className="bi bi-person-badge me-1"></i> {evt.actors.join(', ')}
                        </span>
                      )}
                    </div>

                    <h6 className="text-white fw-bold mb-1">{evt.description}</h6>

                    {evt.supporting_evidence && evt.supporting_evidence.length > 0 && (
                      <div className="pt-2 border-top border-secondary border-opacity-25 mt-2">
                        <div className="d-flex align-items-start gap-2">
                          <i className="bi bi-paperclip text-info small mt-1"></i>
                          <div className="d-flex flex-wrap gap-2">
                            {evt.supporting_evidence.map((evidence, evidenceIdx) => (
                              <span key={evidenceIdx} className="small text-info font-mono">
                                {evidence}
                              </span>
                            ))}
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
