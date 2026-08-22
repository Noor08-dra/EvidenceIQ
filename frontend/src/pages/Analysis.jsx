import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { caseService } from '../services/api';

export default function Analysis() {
  const { id } = useParams();
  const [analysis, setAnalysis] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [generatingReport, setGeneratingReport] = useState(false);

  useEffect(() => {
    loadAnalysis();
  }, [id]);

  async function loadAnalysis() {
    try {
      setLoading(true);
      setError('');
      const data = await caseService.getAnalysis(id);
      setAnalysis(data);
    } catch (err) {
      console.error('Failed to load case analysis:', err);
      if (err.status === 404) {
        // Analysis doesn't exist yet - this is expected
        setAnalysis(null);
      } else if (err.status === 401 || err.status === 403) {
        setError('Access denied. You do not have permission to view this case.');
      } else {
        setError(err.message || 'Failed to load analysis data.');
      }
    } finally {
      setLoading(false);
    }
  }

  async function handleRunAnalysis() {
    try {
      setAnalyzing(true);
      setError('');
      const result = await caseService.analyzeCase(id);
      setAnalysis(result);
    } catch (err) {
      console.error('Failed to analyze case:', err);
      if (err.status === 422) {
        setError('Case cannot be analyzed yet. Please ensure evidence has been uploaded and processed.');
      } else if (err.status === 401 || err.status === 403) {
        setError('Access denied. You do not have permission to analyze this case.');
      } else if (err.status === 502 || err.status === 503) {
        setError('AI analysis service is currently unavailable. Please try again later.');
      } else {
        setError(err.message || 'Failed to analyze case. Please try again.');
      }
    } finally {
      setAnalyzing(false);
    }
  }

  async function handleGenerateReport() {
    try {
      setGeneratingReport(true);
      setError('');
      
      // Call API to get PDF blob
      const pdfBlob = await caseService.generateReport(id);
      
      // Create download link
      const url = window.URL.createObjectURL(pdfBlob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `EvidenceIQ_Case_Report_${id}.pdf`;
      
      // Trigger download
      document.body.appendChild(link);
      link.click();
      
      // Cleanup
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
      
    } catch (err) {
      console.error('Failed to generate report:', err);
      if (err.status === 404) {
        setError('No case analysis is available yet. Please analyze the case before generating a report.');
      } else if (err.status === 422) {
        setError('Case analysis must be completed before generating a report. Please analyze the case first.');
      } else if (err.status === 401 || err.status === 403) {
        setError('You do not have permission to generate this report.');
      } else if (err.status === 500 || err.status === 502 || err.status === 503) {
        setError('Unable to generate the report. Please try again.');
      } else {
        setError(err.message || 'Failed to generate report. Please try again.');
      }
    } finally {
      setGeneratingReport(false);
    }
  }

  const getRiskLevelBadge = (level) => {
    const badges = {
      critical: { class: 'badge-anomaly-high', text: 'CRITICAL SEVERITY' },
      high: { class: 'badge-anomaly-high', text: 'HIGH SEVERITY' },
      medium: { class: 'badge-anomaly-warning', text: 'MEDIUM RISK' },
      low: { class: 'badge bg-success bg-opacity-25 text-success', text: 'LOW RISK' },
      unknown: { class: 'badge bg-secondary', text: 'RISK UNKNOWN' },
    };
    return badges[level] || badges.unknown;
  };

  const formatScamType = (type) => {
    const types = {
      phishing: 'Phishing',
      investment_fraud: 'Investment Fraud',
      romance_scam: 'Romance Scam',
      tech_support_scam: 'Tech Support Scam',
      impersonation: 'Impersonation',
      payment_fraud: 'Payment Fraud',
      loan_scam: 'Loan Scam',
      job_scam: 'Job Scam',
      lottery_scam: 'Lottery Scam',
      extortion: 'Extortion',
      identity_theft: 'Identity Theft',
      cryptocurrency_scam: 'Cryptocurrency Scam',
      other: 'Other',
      unknown: 'Unknown',
    };
    return types[type] || type;
  };

  if (loading) {
    return (
      <div className="text-center py-5">
        <div className="spinner-border text-info mb-3" role="status">
          <span className="visually-hidden">Loading analysis...</span>
        </div>
        <p className="text-secondary small">Loading case analysis...</p>
      </div>
    );
  }

  const analysisData = analysis?.analysis;
  const hasAnalysis = !!analysisData;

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
          <h2 className="fw-bold text-white mb-0">AI Investigation & Pattern Analysis</h2>
        </div>

        <div className="d-flex gap-2">
          {!hasAnalysis && (
            <button
              onClick={handleRunAnalysis}
              disabled={analyzing}
              className="btn btn-info text-dark fw-semibold"
            >
              {analyzing ? (
                <>
                  <span className="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                  Analyzing Evidence...
                </>
              ) : (
                <>
                  <i className="bi bi-lightning-charge me-1"></i> Analyze Case
                </>
              )}
            </button>
          )}
          {hasAnalysis && (
            <>
              <button
                onClick={handleRunAnalysis}
                disabled={analyzing}
                className="btn btn-outline-info"
              >
                {analyzing ? (
                  <>
                    <span className="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                    Re-analyzing...
                  </>
                ) : (
                  <>
                    <i className="bi bi-arrow-clockwise me-1"></i> Re-analyze
                  </>
                )}
              </button>
              <button
                onClick={handleGenerateReport}
                disabled={generatingReport}
                className="btn btn-outline-light"
              >
                {generatingReport ? (
                  <>
                    <span className="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                    Generating...
                  </>
                ) : (
                  <>
                    <i className="bi bi-file-earmark-pdf me-1"></i> Generate Report
                  </>
                )}
              </button>
            </>
          )}
        </div>
      </div>

      {/* Error Banner */}
      {error && (
        <div className="alert alert-danger border-danger border-opacity-25 d-flex align-items-center gap-3 mb-4" role="alert">
          <i className="bi bi-exclamation-triangle-fill text-danger fs-4"></i>
          <div>
            <strong>Analysis Error:</strong> {error}
          </div>
        </div>
      )}

      {/* No Analysis State */}
      {!hasAnalysis && !error && (
        <div className="card shield-card p-5 text-center mb-4">
          <div className="fs-1 text-info mb-3">
            <i className="bi bi-cpu"></i>
          </div>
          <h4 className="text-white fw-bold mb-2">No Analysis Available</h4>
          <p className="text-secondary mb-4">
            This case has not been analyzed yet. Click the "Analyze Case" button above to run AI-powered analysis on all evidence.
          </p>
          <p className="text-secondary small mb-0">
            <i className="bi bi-info-circle me-1"></i>
            Analysis will identify patterns, extract entities, build a timeline, and detect suspicious indicators across all uploaded evidence.
          </p>
        </div>
      )}

      {/* Analysis Results */}
      {hasAnalysis && (
        <>
          {/* Analysis Metrics & Risk Overview */}
          <div className="row g-3 mb-4">
            <div className="col-md-3">
              <div className="card shield-card p-3">
                <span className="text-secondary small">Risk Severity</span>
                <div className="d-flex align-items-center gap-2 mt-2">
                  <span className={`badge ${getRiskLevelBadge(analysisData.financial_loss?.severity || 'unknown').class} fs-6`}>
                    {getRiskLevelBadge(analysisData.financial_loss?.severity || 'unknown').text}
                  </span>
                </div>
              </div>
            </div>
            <div className="col-md-3">
              <div className="card shield-card p-3">
                <span className="text-secondary small">Scam Type</span>
                <span className="fs-6 fw-semibold text-warning mt-1">
                  {formatScamType(analysisData.scam_type)}
                </span>
              </div>
            </div>
            <div className="col-md-3">
              <div className="card shield-card p-3">
                <span className="text-secondary small">Confidence Score</span>
                <span className="fs-3 fw-bold text-info mt-1">
                  {Math.round(analysisData.confidence * 100)}%
                </span>
              </div>
            </div>
            <div className="col-md-3">
              <div className="card shield-card p-3">
                <span className="text-secondary small">Evidence Analyzed</span>
                <span className="fs-3 fw-bold text-success mt-1">
                  {analysisData.evidence_analyzed}
                  {analysisData.evidence_failed > 0 && (
                    <span className="text-secondary fs-6 ms-2">
                      (+{analysisData.evidence_failed} failed)
                    </span>
                  )}
                </span>
              </div>
            </div>
          </div>

          {/* Summary Card */}
          <div className="card shield-card p-4 mb-4">
            <h5 className="text-white mb-3">
              <i className="bi bi-file-text text-info me-2"></i>
              Analysis Summary
            </h5>
            <p className="text-light mb-0">{analysisData.summary}</p>
          </div>

          {/* Financial Loss */}
          {analysisData.financial_loss && (
            <div className="card shield-card p-4 mb-4">
              <h5 className="text-white mb-3">
                <i className="bi bi-cash-stack text-warning me-2"></i>
                Financial Loss
              </h5>
              <div className="row g-3">
                <div className="col-md-6">
                  <div className="p-3 rounded bg-dark border border-warning border-opacity-25">
                    <span className="text-secondary small d-block mb-1">Estimated Amount</span>
                    <span className="fs-4 fw-bold text-warning">
                      {analysisData.financial_loss.currency} {analysisData.financial_loss.amount?.toLocaleString() || 'Unknown'}
                    </span>
                  </div>
                </div>
                <div className="col-md-6">
                  <div className="p-3 rounded bg-dark border border-info border-opacity-25">
                    <span className="text-secondary small d-block mb-1">Confidence</span>
                    <span className="fs-4 fw-bold text-info">
                      {Math.round(analysisData.financial_loss.confidence * 100)}%
                    </span>
                  </div>
                </div>
                <div className="col-12">
                  <p className="text-light mb-2">{analysisData.financial_loss.description}</p>
                  {analysisData.financial_loss.supporting_evidence?.length > 0 && (
                    <div className="pt-2 border-top border-secondary border-opacity-25">
                      <span className="text-secondary small d-block mb-2">Supporting Evidence:</span>
                      <div className="d-flex flex-wrap gap-2">
                        {analysisData.financial_loss.supporting_evidence.map((evidence, idx) => (
                          <span key={idx} className="badge bg-secondary bg-opacity-25 text-info font-mono">
                            <i className="bi bi-paperclip me-1"></i>
                            {evidence}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}

          {/* Suspicious Indicators / Red Flags */}
          {analysisData.suspicious_indicators?.length > 0 && (
            <div className="card shield-card mb-4">
              <div className="card-header bg-transparent border-secondary border-opacity-25 py-3">
                <h5 className="text-white mb-0">
                  <i className="bi bi-exclamation-triangle text-warning me-2"></i>
                  Detected Fraud Patterns & Red Flags ({analysisData.suspicious_indicators.length})
                </h5>
              </div>
              <div className="card-body">
                <div className="row g-3">
                  {analysisData.suspicious_indicators.map((indicator, idx) => (
                    <div key={idx} className="col-12">
                      <div className={`p-3 rounded bg-dark border ${
                        indicator.severity === 'critical' || indicator.severity === 'high' 
                          ? 'border-danger border-opacity-25' 
                          : 'border-warning border-opacity-25'
                      }`}>
                        <div className="d-flex justify-content-between align-items-center mb-2">
                          <span className={`fw-semibold ${
                            indicator.severity === 'critical' || indicator.severity === 'high'
                              ? 'text-danger'
                              : 'text-warning'
                          }`}>
                            {indicator.indicator}
                          </span>
                          <span className={`badge ${getRiskLevelBadge(indicator.severity).class}`}>
                            {indicator.severity.toUpperCase()} 
                            <span className="ms-1">({Math.round(indicator.confidence * 100)}%)</span>
                          </span>
                        </div>
                        <p className="text-secondary small mb-2">{indicator.description}</p>
                        {indicator.supporting_evidence?.length > 0 && (
                          <div className="pt-2 border-top border-secondary border-opacity-25 mt-2">
                            <div className="d-flex flex-wrap gap-2">
                              {indicator.supporting_evidence.map((evidence, evidenceIdx) => (
                                <span key={evidenceIdx} className="small text-info font-mono">
                                  <i className="bi bi-paperclip me-1"></i>
                                  {evidence}
                                </span>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* Entity Relationship Map */}
          {analysisData.entities?.length > 0 && (
            <div className="card shield-card mb-4">
              <div className="card-header bg-transparent border-secondary border-opacity-25 py-3">
                <h5 className="text-white mb-0">
                  <i className="bi bi-diagram-3 text-info me-2"></i>
                  Identified Entities & Relationships ({analysisData.entities.length})
                </h5>
              </div>
              <div className="table-responsive">
                <table className="table table-dark table-hover mb-0 align-middle">
                  <thead>
                    <tr className="text-secondary small border-secondary border-opacity-25">
                      <th scope="col" className="ps-3">Entity Type</th>
                      <th scope="col">Identifier</th>
                      <th scope="col">Context</th>
                      <th scope="col">Confidence</th>
                      <th scope="col">Evidence</th>
                    </tr>
                  </thead>
                  <tbody>
                    {analysisData.entities.map((entity, idx) => (
                      <tr key={idx} className="border-secondary border-opacity-25">
                        <td className="ps-3">
                          <span className="badge bg-secondary bg-opacity-25 text-info">
                            {entity.entity_type}
                          </span>
                        </td>
                        <td className="font-mono text-light">{entity.name}</td>
                        <td className="text-secondary small">{entity.context || '-'}</td>
                        <td>
                          <span className="text-info small">{Math.round(entity.confidence * 100)}%</span>
                        </td>
                        <td className="font-mono text-secondary small">
                          {entity.supporting_evidence?.slice(0, 2).join(', ') || '-'}
                          {entity.supporting_evidence?.length > 2 && (
                            <span className="text-info ms-1">+{entity.supporting_evidence.length - 2} more</span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* Evidence Correlations */}
          {analysisData.evidence_correlations?.length > 0 && (
            <div className="card shield-card mb-4">
              <div className="card-header bg-transparent border-secondary border-opacity-25 py-3">
                <h5 className="text-white mb-0">
                  <i className="bi bi-link-45deg text-info me-2"></i>
                  Cross-Evidence Correlations ({analysisData.evidence_correlations.length})
                </h5>
              </div>
              <div className="card-body">
                <div className="row g-3">
                  {analysisData.evidence_correlations.map((correlation, idx) => (
                    <div key={idx} className="col-12">
                      <div className="p-3 rounded bg-dark border border-info border-opacity-25">
                        <div className="d-flex justify-content-between align-items-start mb-2">
                          <div>
                            <span className="badge bg-info bg-opacity-25 text-info me-2">
                              {correlation.correlation_type}
                            </span>
                            <span className="text-secondary small">
                              {Math.round(correlation.confidence * 100)}% confidence
                            </span>
                          </div>
                        </div>
                        <p className="text-light small mb-2">{correlation.description}</p>
                        <div className="pt-2 border-top border-secondary border-opacity-25">
                          <span className="text-secondary small d-block mb-2">Evidence Files:</span>
                          <div className="d-flex flex-wrap gap-2">
                            {correlation.evidence_files.map((file, fileIdx) => (
                              <span key={fileIdx} className="badge bg-secondary bg-opacity-25 text-info font-mono">
                                <i className="bi bi-paperclip me-1"></i>
                                {file}
                              </span>
                            ))}
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* Key Findings */}
          {analysisData.key_findings?.length > 0 && (
            <div className="card shield-card mb-4">
              <div className="card-header bg-transparent border-secondary border-opacity-25 py-3">
                <h5 className="text-white mb-0">
                  <i className="bi bi-star text-warning me-2"></i>
                  Key Findings ({analysisData.key_findings.length})
                </h5>
              </div>
              <div className="card-body">
                <div className="row g-3">
                  {analysisData.key_findings.map((finding, idx) => (
                    <div key={idx} className="col-12">
                      <div className="p-3 rounded bg-dark border border-warning border-opacity-25">
                        <div className="d-flex justify-content-between align-items-start mb-2">
                          <span className="fw-semibold text-warning">
                            {finding.finding}
                          </span>
                          <div className="d-flex gap-2">
                            <span className="badge bg-warning bg-opacity-25 text-warning">
                              {finding.importance}
                            </span>
                            <span className="text-secondary small">
                              {Math.round(finding.confidence * 100)}%
                            </span>
                          </div>
                        </div>
                        {finding.supporting_evidence?.length > 0 && (
                          <div className="pt-2 border-top border-secondary border-opacity-25 mt-2">
                            <div className="d-flex flex-wrap gap-2">
                              {finding.supporting_evidence.map((evidence, evidenceIdx) => (
                                <span key={evidenceIdx} className="small text-info font-mono">
                                  <i className="bi bi-paperclip me-1"></i>
                                  {evidence}
                                </span>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* Recommendations */}
          {analysisData.recommendations?.length > 0 && (
            <div className="card shield-card">
              <div className="card-header bg-transparent border-secondary border-opacity-25 py-3">
                <h5 className="text-white mb-0">
                  <i className="bi bi-lightbulb text-info me-2"></i>
                  Recommended Actions ({analysisData.recommendations.length})
                </h5>
              </div>
              <div className="card-body">
                <ul className="list-unstyled mb-0">
                  {analysisData.recommendations.map((recommendation, idx) => (
                    <li key={idx} className="mb-2 d-flex align-items-start gap-2">
                      <i className="bi bi-check-circle-fill text-success mt-1"></i>
                      <span className="text-light">{recommendation}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}
