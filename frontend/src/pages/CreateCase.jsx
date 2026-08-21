import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { caseService } from '../services/api';

export default function CreateCase() {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    title: '',
    description: '',
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (!formData.title.trim()) {
      setError('Please provide a title for the case.');
      return;
    }

    setLoading(true);

    try {
      const createdCase = await caseService.create({
        title: formData.title.trim(),
        description: formData.description.trim(),
      });
      // Redirect to the newly created case details page
      navigate(`/cases/${createdCase.id}`);
    } catch (err) {
      console.error('Failed to create case:', err);
      setError(err.message || 'Failed to create case. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="row justify-content-center py-3">
      <div className="col-12 col-lg-8">
        <div className="d-flex align-items-center gap-2 mb-4">
          <Link to="/dashboard" className="btn btn-sm btn-outline-secondary">
            <i className="bi bi-arrow-left"></i>
          </Link>
          <div>
            <h3 className="fw-bold text-white mb-0">Create Fraud Case</h3>
            <span className="text-secondary small">Document incident details to begin evidence aggregation</span>
          </div>
        </div>

        {error && (
          <div className="alert alert-danger border-0 bg-danger bg-opacity-10 text-danger py-2 px-3 small d-flex align-items-center gap-2 mb-4" role="alert">
            <i className="bi bi-exclamation-triangle-fill flex-shrink-0"></i>
            <div>{error}</div>
          </div>
        )}

        <div className="card shield-card p-4 p-sm-5">
          <form onSubmit={handleSubmit}>
            <div className="mb-4">
              <label className="form-label text-light small fw-medium">Case Title *</label>
              <input
                type="text"
                name="title"
                className="form-control bg-dark text-light border-secondary border-opacity-25"
                placeholder="e.g. Fake Crypto Trading Platform / WhatsApp Investment Group"
                value={formData.title}
                onChange={handleChange}
                required
                disabled={loading}
              />
              <div className="form-text text-secondary small">
                Give this investigation a clear, recognizable name.
              </div>
            </div>

            <div className="mb-4">
              <label className="form-label text-light small fw-medium">Case Description / Narrative</label>
              <textarea
                name="description"
                rows="5"
                className="form-control bg-dark text-light border-secondary border-opacity-25"
                placeholder="Describe how initial contact occurred, suspect phone numbers, websites, financial institutions involved, or initial loss estimates..."
                value={formData.description}
                onChange={handleChange}
                disabled={loading}
              ></textarea>
              <div className="form-text text-secondary small">
                You can upload specific screenshots, chat logs, and receipts in the next step.
              </div>
            </div>

            <div className="d-flex justify-content-end gap-2">
              <Link to="/dashboard" className="btn btn-outline-secondary" disabled={loading}>
                Cancel
              </Link>
              <button
                type="submit"
                className="btn btn-info text-dark fw-semibold px-4"
                disabled={loading}
              >
                {loading ? (
                  <>
                    <span className="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                    Creating Case...
                  </>
                ) : (
                  <>
                    Create Case <i className="bi bi-arrow-right ms-1"></i>
                  </>
                )}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}
