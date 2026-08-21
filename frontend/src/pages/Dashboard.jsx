import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { caseService } from '../services/api';
import { formatDate } from '../utils/formatters';

export default function Dashboard() {
  const { user } = useAuth();
  const [cases, setCases] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    async function loadCases() {
      try {
        setLoading(true);
        const data = await caseService.list();
        setCases(Array.isArray(data) ? data : []);
      } catch (err) {
        console.error('Failed to load cases:', err);
        setError('Unable to load your cases. Please check your connection.');
      } finally {
        setLoading(false);
      }
    }

    loadCases();
  }, []);

  const displayName = user?.full_name || user?.email?.split('@')[0] || 'Investigator';

  return (
    <div>
      {/* Header with Personalized Welcome */}
      <div className="d-flex flex-column flex-md-row justify-content-between align-items-md-center gap-3 mb-4">
        <div>
          <h2 className="fw-bold text-white mb-1">
            Welcome back, <span className="text-info">{displayName}</span>
          </h2>
          <p className="text-secondary mb-0">
            Manage your active fraud cases, upload evidence, and generate investigation dossiers
          </p>
        </div>
        <Link to="/cases/new" className="btn btn-info text-dark fw-semibold">
          <i className="bi bi-plus-lg me-1"></i> Create New Case
        </Link>
      </div>

      {error && (
        <div className="alert alert-warning border-0 bg-warning bg-opacity-10 text-warning py-2 px-3 small d-flex align-items-center gap-2 mb-4" role="alert">
          <i className="bi bi-exclamation-triangle flex-shrink-0"></i>
          <div>{error}</div>
        </div>
      )}

      {/* Metrics Row */}
      <div className="row g-3 mb-4">
        <div className="col-6 col-lg-4">
          <div className="card shield-card p-3">
            <span className="text-secondary small">Total Active Cases</span>
            <span className="fs-3 fw-bold text-white mt-1">
              {loading ? '-' : cases.length}
            </span>
          </div>
        </div>
        <div className="col-6 col-lg-4">
          <div className="card shield-card p-3">
            <span className="text-secondary small">Account Email</span>
            <span className="fs-6 fw-semibold text-info mt-2 text-truncate font-mono">
              {user?.email || 'N/A'}
            </span>
          </div>
        </div>
        <div className="col-12 col-lg-4">
          <div className="card shield-card p-3">
            <span className="text-secondary small">Investigation Status</span>
            <span className="fs-6 fw-semibold text-success mt-2">
              <i className="bi bi-check-circle-fill me-1"></i> Account Ready
            </span>
          </div>
        </div>
      </div>

      {/* Cases List */}
      <div className="card shield-card">
        <div className="card-header bg-transparent border-secondary border-opacity-25 py-3 d-flex justify-content-between align-items-center">
          <h5 className="text-white mb-0">Your Fraud Cases</h5>
          <span className="badge bg-dark border border-secondary text-secondary">
            {cases.length} {cases.length === 1 ? 'case' : 'cases'}
          </span>
        </div>

        {loading ? (
          <div className="text-center py-5">
            <div className="spinner-border text-info mb-2" role="status">
              <span className="visually-hidden">Loading cases...</span>
            </div>
            <p className="text-secondary small">Retrieving case files...</p>
          </div>
        ) : cases.length === 0 ? (
          <div className="text-center py-5 px-4">
            <div className="d-inline-flex p-3 rounded-circle bg-dark border border-secondary border-opacity-25 text-info mb-3">
              <i className="bi bi-folder-plus fs-2"></i>
            </div>
            <h5 className="text-white fw-bold">No Fraud Cases Created Yet</h5>
            <p className="text-secondary small mx-auto mb-4" style={{ maxWidth: '480px' }}>
              Create your first case to organize transaction receipts, chat screenshots, emails, and start the AI fraud analysis workflow.
            </p>
            <Link to="/cases/new" className="btn btn-info text-dark fw-semibold px-4">
              <i className="bi bi-plus-circle me-1"></i> Create Your First Case
            </Link>
          </div>
        ) : (
          <div className="table-responsive">
            <table className="table table-dark table-hover mb-0 align-middle">
              <thead>
                <tr className="text-secondary small border-secondary border-opacity-25">
                  <th scope="col" className="ps-3">Case Title</th>
                  <th scope="col">Status</th>
                  <th scope="col">Date Created</th>
                  <th scope="col" className="text-end pe-3">Actions</th>
                </tr>
              </thead>
              <tbody>
                {cases.map((c) => (
                  <tr key={c.id} className="border-secondary border-opacity-25">
                    <td className="ps-3">
                      <Link to={`/cases/${c.id}`} className="text-light fw-medium text-decoration-none hover-info">
                        {c.title}
                      </Link>
                      {c.description && (
                        <div className="text-secondary small text-truncate" style={{ maxWidth: '400px' }}>
                          {c.description}
                        </div>
                      )}
                      <div className="small font-mono text-secondary">{c.id}</div>
                    </td>
                    <td>
                      <span className="badge bg-success bg-opacity-25 text-success border border-success border-opacity-50">
                        {c.status || 'active'}
                      </span>
                    </td>
                    <td className="text-secondary small">{formatDate(c.created_at)}</td>
                    <td className="text-end pe-3">
                      <div className="btn-group btn-group-sm">
                        <Link to={`/cases/${c.id}`} className="btn btn-outline-secondary" title="View Case">
                          <i className="bi bi-eye"></i> Details
                        </Link>
                        <Link to={`/cases/${c.id}/evidence`} className="btn btn-outline-info" title="Evidence Upload">
                          <i className="bi bi-upload"></i>
                        </Link>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
