import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { formatBytes, formatDate } from '../utils/formatters';
import { evidenceService } from '../services/api';

export default function EvidenceUpload() {
  const { id } = useParams();
  const [selectedFile, setSelectedFile] = useState(null);
  const [evidenceList, setEvidenceList] = useState([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [deletingId, setDeletingId] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const loadEvidence = async () => {
    try {
      setLoading(true);
      setError('');
      const items = await evidenceService.listByCase(id);
      setEvidenceList(Array.isArray(items) ? items : []);
    } catch (err) {
      console.error('Failed to load evidence:', err);
      setError(err.message || 'Unable to load evidence list.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadEvidence();
  }, [id]);

  const handleFileSelection = (e) => {
    const files = e.target.files;
    if (!files || files.length === 0) {
      setSelectedFile(null);
      return;
    }
    setSelectedFile(files[0]);
    setError('');
    setSuccess('');
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      setError('Please select a file before uploading.');
      return;
    }

    try {
      setUploading(true);
      setUploadProgress(0);
      setError('');
      setSuccess('');
      await evidenceService.upload(id, selectedFile, setUploadProgress);
      setSuccess('Evidence uploaded successfully.');
      setSelectedFile(null);

      const input = document.getElementById('evidence-file-input');
      if (input) input.value = '';

      await loadEvidence();
    } catch (err) {
      console.error('Upload failed:', err);
      setError(err.message || 'Upload failed. Please try again.');
    } finally {
      setUploading(false);
      setUploadProgress(0);
    }
  };

  const handleDelete = async (evidenceId) => {
    try {
      setDeletingId(evidenceId);
      setError('');
      setSuccess('');
      await evidenceService.delete(evidenceId);
      setEvidenceList((prev) => prev.filter((item) => item.id !== evidenceId));
      setSuccess('Evidence deleted successfully.');
    } catch (err) {
      console.error('Delete failed:', err);
      setError(err.message || 'Failed to delete evidence.');
    } finally {
      setDeletingId('');
    }
  };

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
          <h2 className="fw-bold text-white mb-0">Evidence Vault & Ingestion</h2>
        </div>

        <div className="d-flex gap-2">
          <button onClick={loadEvidence} className="btn btn-outline-secondary" disabled={loading || uploading}>
            <i className="bi bi-arrow-clockwise me-1"></i> Refresh
          </button>
          <Link to={`/cases/${id}/timeline`} className="btn btn-outline-info">
            <i className="bi bi-clock-history me-1"></i> View Timeline
          </Link>
          <Link to={`/cases/${id}/analysis`} className="btn btn-info text-dark fw-semibold">
            <i className="bi bi-cpu me-1"></i> Proceed to AI Analysis
          </Link>
        </div>
      </div>

      {/* Upload Dropzone */}
      <div className="card shield-card p-4 mb-4">
        <label htmlFor="evidence-file-input" className="upload-dropzone d-block mb-0">
          <input
            type="file"
            id="evidence-file-input"
            className="d-none"
            accept=".png,.jpg,.jpeg,.webp,.pdf,.doc,.docx,.txt,.csv,.json,.eml"
            onChange={handleFileSelection}
          />
          <div className="fs-1 text-info mb-2">
            <i className="bi bi-cloud-arrow-up"></i>
          </div>
          <h5 className="text-white mb-1">Drag & Drop Evidence Files Here, or Click to Browse</h5>
          <p className="text-secondary small mb-3">
            Supported formats: Screenshots (PNG, JPG), PDF Statements, Chat Exports (TXT), Emails (EML), Documents
          </p>
          <span className="btn btn-sm btn-outline-info px-3">
            <i className="bi bi-folder-plus me-1"></i> Select Files
          </span>
        </label>

        {selectedFile && (
          <div className="mt-3 p-3 rounded border border-secondary border-opacity-25 bg-dark">
            <div className="text-light small">
              <strong>Selected:</strong> {selectedFile.name}
            </div>
            <div className="text-secondary small">Size: {formatBytes(selectedFile.size)}</div>
          </div>
        )}

        <div className="d-flex flex-wrap gap-2 mt-3">
          <button className="btn btn-info text-dark fw-semibold" onClick={handleUpload} disabled={!selectedFile || uploading}>
            {uploading ? (
              <>
                <span className="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                Uploading...
              </>
            ) : (
              <>
                <i className="bi bi-cloud-upload me-1"></i> Upload Evidence
              </>
            )}
          </button>
        </div>

        {uploading && (
          <div className="mt-3">
            <div className="progress" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow={uploadProgress}>
              <div className="progress-bar progress-bar-striped progress-bar-animated bg-info text-dark" style={{ width: `${uploadProgress}%` }}>
                {uploadProgress}%
              </div>
            </div>
          </div>
        )}
      </div>

      {error && (
        <div className="alert alert-danger border-0 bg-danger bg-opacity-10 text-danger py-2 px-3 small d-flex align-items-center gap-2 mb-4" role="alert">
          <i className="bi bi-exclamation-triangle-fill flex-shrink-0"></i>
          <div>{error}</div>
        </div>
      )}

      {success && (
        <div className="alert alert-success border-0 bg-success bg-opacity-10 text-success py-2 px-3 small d-flex align-items-center gap-2 mb-4" role="alert">
          <i className="bi bi-check-circle-fill flex-shrink-0"></i>
          <div>{success}</div>
        </div>
      )}

      {/* Uploaded Evidence Table */}
      <div className="card shield-card">
        <div className="card-header bg-transparent border-secondary border-opacity-25 py-3 d-flex justify-content-between align-items-center">
          <h5 className="text-white mb-0">Uploaded Evidence Items</h5>
          <span className="badge badge-evidence">{evidenceList.length} files attached</span>
        </div>

        {loading ? (
          <div className="text-center py-4">
            <div className="spinner-border text-info mb-2" role="status">
              <span className="visually-hidden">Loading evidence...</span>
            </div>
            <p className="text-secondary small mb-0">Loading evidence list...</p>
          </div>
        ) : evidenceList.length === 0 ? (
          <div className="text-center py-4 px-3">
            <p className="text-secondary small mb-0">No evidence uploaded yet for this case.</p>
          </div>
        ) : (
        <div className="table-responsive">
          <table className="table table-dark table-hover mb-0 align-middle">
            <thead>
              <tr className="text-secondary small border-secondary border-opacity-25">
                <th scope="col" className="ps-3">File Name</th>
                <th scope="col">Type</th>
                <th scope="col">Size</th>
                <th scope="col">Uploaded</th>
                <th scope="col">Ingestion Status</th>
                <th scope="col" className="text-end pe-3">Actions</th>
              </tr>
            </thead>
            <tbody>
              {evidenceList.map((item) => (
                <tr key={item.id} className="border-secondary border-opacity-25">
                  <td className="ps-3">
                    <div className="d-flex align-items-center gap-2">
                      <i className="bi bi-file-earmark-code text-info"></i>
                      <span className="text-light fw-medium">{item.original_filename}</span>
                    </div>
                    <span className="small font-mono text-secondary">{item.id}</span>
                  </td>
                  <td>
                    <span className="badge bg-secondary bg-opacity-25 text-light">{item.file_type || 'unknown'}</span>
                  </td>
                  <td className="text-secondary small font-mono">{formatBytes(item.file_size)}</td>
                  <td className="text-secondary small">{formatDate(item.created_at)}</td>
                  <td>
                    <span className="badge bg-success bg-opacity-25 text-success border border-success border-opacity-50">
                      stored
                    </span>
                  </td>
                  <td className="text-end pe-3">
                    <button
                      className="btn btn-sm btn-outline-danger"
                      title="Remove Evidence"
                      onClick={() => handleDelete(item.id)}
                      disabled={deletingId === item.id}
                    >
                      {deletingId === item.id ? (
                        <span className="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span>
                      ) : (
                        <i className="bi bi-trash"></i>
                      )}
                    </button>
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
