import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { caseService } from '../services/api';
import { formatDate } from '../utils/formatters';

export default function CaseDetails() {
  const { id } = useParams();
  const [caseData, setCaseData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    async function loadCase() {
      try {
        setLoading(true);
        const data = await caseService.get(id);
        setCaseData(data);
      } catch (err) {
        console.error('Failed to load case:', err);
        setError(err.message || 'Case not found or access denied.');
      } finally {
        setLoading(false);
      }
    }

    loadCase();
  }, [id]);

  if (loading) {
    return (
      <div className="text-center py-5">
        <div className="spinner-border text-info mb-3" role="status">
          <span className="visually-hidden">Loading case...</span>
        </div>
        <p className="text-secondary small">Loading case details...</p>
      </div>
    );
  }

  if (error || !caseData) {
    return (
      <div className="card shield-card p-5 text-center my-4">
        <div className="fs-1 text-danger mb-3">
          <i className="bi bi-exclamation-octagon"></i>
        </div>
        <h4 className="text-white fw-bold">Case Not Available</h4>
        <p className="text-secondary mb-4">{error || 'This case could not be located or you do not have permission to view it.'}</p>
        <Link to="/dashboard" className="btn btn-outline-info align-self-center">
          <i className="bi bi-arrow-left me-1"></i> Return to Dashboard
        </Link>
      </div>
    );
  }

  return (
    <div>
      {/* Top Breadcrumb & Actions */}
      <div className="d-flex flex-column flex-md-row justify-content-between align-items-md-center gap-3 mb-4">
        <div>
          <div className="d-flex align-items-center gap-2 mb-1">
            <Link to="/dashboard" className="text-secondary text-decoration-none small">
              <i className="bi bi-arrow-left me-1"></i> Back to Dashboard
            </Link>
            <span className="text-secondary">•</span>
            <span className="badge bg-dark border border-secondary text-secondary font-mono small">{caseData.id}</span>
          </div>
          <h2 className="fw-bold text-white mb-0">{caseData.title}</h2>
        </div>

        <div className="d-flex gap-2">
          <Link to={`/cases/${caseData.id}/evidence`} className="btn btn-outline-info">
            <i className="bi bi-upload me-1"></i> Upload Evidence
          </Link>
          <Link to={`/cases/${caseData.id}/report`} className="btn btn-info text-dark fw-semibold">
            <i className="bi bi-file-earmark-pdf me-1"></i> Police Report
          </Link>
        </div>
      </div>

      {/* Case Quick Overview Info */}
      <div className="row g-3 mb-4">
        <div className="col-md-4">
          <div className="card shield-card p-3">
            <span className="text-secondary small">Case Status</span>
            <span className="badge bg-success bg-opacity-25 text-success border border-success border-opacity-50 mt-2 align-self-start text-uppercase">
              {caseData.status || 'ACTIVE'}
            </span>
          </div>
        </div>
        <div className="col-md-4">
          <div className="card shield-card p-3">
            <span className="text-secondary small">Date Opened</span>
            <span className="fs-6 fw-semibold text-light mt-2 font-mono">
              {formatDate(caseData.created_at)}
            </span>
          </div>
        </div>
        <div className="col-md-4">
          <div className="card shield-card p-3">
            <span className="text-secondary small">Last Updated</span>
            <span className="fs-6 fw-semibold text-light mt-2 font-mono">
              {formatDate(caseData.updated_at)}
            </span>
          </div>
        </div>
      </div>

      {/* Case Narrative Section */}
      <div className="card shield-card p-4 mb-4">
        <h5 className="text-white mb-2">Case Narrative & Summary</h5>
        <p className="text-secondary mb-0">
          {caseData.description || 'No detailed narrative provided for this case.'}
        </p>
      </div>

      {/* Investigation Modules Navigation Placeholders */}
      <h5 className="text-white mb-3">Investigation Modules</h5>
      <div className="row g-4">
        <div className="col-md-3">
          <div className="card shield-card shield-card-interactive p-4 h-100">
            <div className="fs-2 text-info mb-2">
              <i className="bi bi-file-earmark-medical"></i>
            </div>
            <h6 className="text-white fw-bold">Evidence Vault</h6>
            <p className="text-secondary small flex-grow-1">
              Store screenshots, chat exports, transaction receipts, and PDF bank statements.
            </p>
            <Link to={`/cases/${caseData.id}/evidence`} className="btn btn-sm btn-outline-light mt-2">
              Manage Evidence <i className="bi bi-arrow-right ms-1"></i>
            </Link>
          </div>
        </div>

        <div className="col-md-3">
          <div className="card shield-card shield-card-interactive p-4 h-100">
            <div className="fs-2 text-info mb-2">
              <i className="bi bi-clock-history"></i>
            </div>
            <h6 className="text-white fw-bold">Incident Timeline</h6>
            <p className="text-secondary small flex-grow-1">
              Reconstructed sequence of communications, payments, and suspect interactions.
            </p>
            <Link to={`/cases/${caseData.id}/timeline`} className="btn btn-sm btn-outline-light mt-2">
              View Timeline <i className="bi bi-arrow-right ms-1"></i>
            </Link>
          </div>
        </div>

        <div className="col-md-3">
          <div className="card shield-card shield-card-interactive p-4 h-100">
            <div className="fs-2 text-info mb-2">
              <i className="bi bi-cpu"></i>
            </div>
            <h6 className="text-white fw-bold">AI Pattern Analysis</h6>
            <p className="text-secondary small flex-grow-1">
              Detect suspicious patterns, correlated entities, and flagged fraudulent indicators.
            </p>
            <Link to={`/cases/${caseData.id}/analysis`} className="btn btn-sm btn-outline-light mt-2">
              Run Analysis <i className="bi bi-arrow-right ms-1"></i>
            </Link>
          </div>
        </div>

        <div className="col-md-3">
          <div className="card shield-card shield-card-interactive p-4 h-100">
            <div className="fs-2 text-info mb-2">
              <i className="bi bi-file-earmark-pdf"></i>
            </div>
            <h6 className="text-white fw-bold">Police-Ready Report</h6>
            <p className="text-secondary small flex-grow-1">
              Generate standardized formal complaint dossiers for law enforcement & banks.
            </p>
            <Link to={`/cases/${caseData.id}/report`} className="btn btn-sm btn-outline-light mt-2">
              View Report <i className="bi bi-arrow-right ms-1"></i>
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
