import React, { useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { formatBytes, formatDate } from '../utils/formatters';

export default function EvidenceUpload() {
  const { id } = useParams();
  const [evidenceList, setEvidenceList] = useState([
    {
      id: 'evi-101',
      file_name: 'WhatsApp_Chat_Export_Scammer.txt',
      file_type: 'chat_export',
      file_size_bytes: 48200,
      uploaded_at: '2026-08-15T11:00:00Z',
      status: 'indexed',
    },
    {
      id: 'evi-102',
      file_name: 'USDT_Binance_Transfer_Proof.pdf',
      file_type: 'pdf',
      file_size_bytes: 312000,
      uploaded_at: '2026-08-15T11:05:00Z',
      status: 'indexed',
    },
    {
      id: 'evi-103',
      file_name: 'Telegram_Investment_Group_Screenshot.png',
      file_type: 'image',
      file_size_bytes: 1450000,
      uploaded_at: '2026-08-15T11:10:00Z',
      status: 'indexed',
    },
  ]);

  const handleSimulatedUpload = (e) => {
    const files = e.target.files;
    if (!files || files.length === 0) return;

    const newItems = Array.from(files).map((f, idx) => ({
      id: `evi-${Date.now()}-${idx}`,
      file_name: f.name,
      file_type: f.type || 'document',
      file_size_bytes: f.size,
      uploaded_at: new Date().toISOString(),
      status: 'queued',
    }));

    setEvidenceList([...newItems, ...evidenceList]);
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
            multiple
            accept=".png,.jpg,.jpeg,.pdf,.txt,.docx,.csv,.eml"
            onChange={handleSimulatedUpload}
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
      </div>

      {/* Uploaded Evidence Table */}
      <div className="card shield-card">
        <div className="card-header bg-transparent border-secondary border-opacity-25 py-3 d-flex justify-content-between align-items-center">
          <h5 className="text-white mb-0">Uploaded Evidence Items</h5>
          <span className="badge badge-evidence">{evidenceList.length} files attached</span>
        </div>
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
                      <span className="text-light fw-medium">{item.file_name}</span>
                    </div>
                    <span className="small font-mono text-secondary">{item.id}</span>
                  </td>
                  <td>
                    <span className="badge bg-secondary bg-opacity-25 text-light">{item.file_type}</span>
                  </td>
                  <td className="text-secondary small font-mono">{formatBytes(item.file_size_bytes)}</td>
                  <td className="text-secondary small">{formatDate(item.uploaded_at)}</td>
                  <td>
                    <span className="badge bg-success bg-opacity-25 text-success border border-success border-opacity-50">
                      {item.status}
                    </span>
                  </td>
                  <td className="text-end pe-3">
                    <button className="btn btn-sm btn-outline-danger" title="Remove Evidence">
                      <i className="bi bi-trash"></i>
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
