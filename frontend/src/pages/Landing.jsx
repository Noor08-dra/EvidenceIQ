import React from 'react';
import { Link } from 'react-router-dom';

export default function Landing() {
  return (
    <div className="py-5">
      {/* Hero Section */}
      <div className="text-center py-5">
        <div className="d-inline-flex align-items-center gap-2 px-3 py-1 rounded-pill bg-dark border border-info border-opacity-25 text-info small mb-4">
          <i className="bi bi-shield-check"></i>
          <span>Fraud Evidence & AI Analysis Platform</span>
        </div>
        <h1 className="display-4 fw-bold text-white mb-3">
          Turn Chaotic Fraud Evidence into <br />
          <span className="text-info">Structured, Police-Ready Reports</span>
        </h1>
        <p className="lead text-secondary mx-auto mb-5" style={{ maxWidth: '720px' }}>
          ScamShield helps victims of phishing, crypto scams, and unauthorized transactions 
          organize screenshots, PDFs, emails, and chat exports into chronological timelines 
          and actionable investigation packages.
        </p>
        <div className="d-flex justify-content-center gap-3">
          <Link to="/dashboard" className="btn btn-info btn-lg px-4 fw-semibold text-dark">
            <i className="bi bi-speedometer2 me-2"></i> Open Dashboard
          </Link>
          <Link to="/cases/new" className="btn btn-outline-light btn-lg px-4">
            <i className="bi bi-plus-circle me-2"></i> Create New Case
          </Link>
        </div>
      </div>

      {/* Feature Cards */}
      <div className="row g-4 mt-4">
        <div className="col-md-4">
          <div className="card h-100 shield-card p-4">
            <div className="fs-1 text-info mb-3">
              <i className="bi bi-folder-check"></i>
            </div>
            <h5 className="card-title text-white">Centralized Evidence</h5>
            <p className="card-text text-secondary">
              Upload bank slips, WhatsApp/Telegram chats, emails, and screenshots in one secure workspace.
            </p>
          </div>
        </div>

        <div className="col-md-4">
          <div className="card h-100 shield-card p-4">
            <div className="fs-1 text-info mb-3">
              <i className="bi bi-clock-history"></i>
            </div>
            <h5 className="card-title text-white">Automated Timeline</h5>
            <p className="card-text text-secondary">
              Reconstruct the precise sequence of fraud events chronologically across multiple platforms.
            </p>
          </div>
        </div>

        <div className="col-md-4">
          <div className="card h-100 shield-card p-4">
            <div className="fs-1 text-info mb-3">
              <i className="bi bi-file-earmark-pdf"></i>
            </div>
            <h5 className="card-title text-white">Police-Ready Reports</h5>
            <p className="card-text text-secondary">
              Generate standardized legal and law-enforcement fraud dossiers with cryptographic file hashes.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
