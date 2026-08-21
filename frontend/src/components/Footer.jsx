import React from 'react';

export default function Footer() {
  return (
    <footer className="mt-auto py-4 border-top border-secondary border-opacity-25" style={{ backgroundColor: '#0e1422' }}>
      <div className="container text-center text-md-start">
        <div className="row align-items-center gy-3">
          <div className="col-md-6">
            <div className="d-flex align-items-center gap-2 mb-1">
              <i className="bi bi-shield-check text-info"></i>
              <span className="fw-semibold text-light">ScamShield Platform</span>
            </div>
            <p className="small text-secondary mb-0">
              Empowering fraud victims with structured evidence management and AI-assisted investigation tools.
            </p>
          </div>
          <div className="col-md-6 text-md-end">
            <span className="badge bg-dark border border-secondary text-secondary small">
              <i className="bi bi-code-slash me-1"></i> Foundation Architecture v0.1.0
            </span>
          </div>
        </div>
      </div>
    </footer>
  );
}
