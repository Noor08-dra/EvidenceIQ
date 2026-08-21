import React, { useState } from 'react';
import { useParams, Link } from 'react-router-dom';

export default function Analysis() {
  const { id } = useParams();
  const [analyzing, setAnalyzing] = useState(false);

  const handleRunAnalysis = () => {
    setAnalyzing(true);
    setTimeout(() => {
      setAnalyzing(false);
    }, 1500);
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
          <h2 className="fw-bold text-white mb-0">AI Investigation & Pattern Analysis</h2>
        </div>

        <div className="d-flex gap-2">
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
                <i className="bi bi-lightning-charge me-1"></i> Trigger Claude AI Analysis
              </>
            )}
          </button>
          <Link to={`/cases/${id}/report`} className="btn btn-outline-light">
            <i className="bi bi-file-earmark-pdf me-1"></i> Generate Report
          </Link>
        </div>
      </div>

      {/* Integration Notice Banner */}
      <div className="alert alert-dark border-info border-opacity-25 d-flex align-items-center gap-3 mb-4" role="alert">
        <i className="bi bi-info-circle-fill text-info fs-4"></i>
        <div>
          <strong className="text-info">Architecture Ready:</strong> Claude API analysis pipeline interface is established in the backend service layer. Live LLM execution and automated vector correlation will be connected in subsequent development phases.
        </div>
      </div>

      {/* Analysis Metrics & Risk Overview */}
      <div className="row g-3 mb-4">
        <div className="col-md-4">
          <div className="card shield-card p-3">
            <span className="text-secondary small">Estimated Risk Severity</span>
            <div className="d-flex align-items-center gap-2 mt-2">
              <span className="badge badge-anomaly-high fs-6">HIGH SEVERITY</span>
              <span className="text-secondary small font-mono">Score: 88/100</span>
            </div>
          </div>
        </div>
        <div className="col-md-4">
          <div className="card shield-card p-3">
            <span className="text-secondary small">Flagged Red Flags & Anomalies</span>
            <span className="fs-3 fw-bold text-warning mt-1">4 Detected</span>
          </div>
        </div>
        <div className="col-md-4">
          <div className="card shield-card p-3">
            <span className="text-secondary small">Extracted Entity Identifiers</span>
            <span className="fs-3 fw-bold text-info mt-1">6 Entities</span>
          </div>
        </div>
      </div>

      {/* Detected Anomalies Card */}
      <div className="card shield-card mb-4">
        <div className="card-header bg-transparent border-secondary border-opacity-25 py-3">
          <h5 className="text-white mb-0">
            <i className="bi bi-exclamation-triangle text-warning me-2"></i>
            Detected Fraud Patterns & Anomalies
          </h5>
        </div>
        <div className="card-body">
          <div className="row g-3">
            <div className="col-12">
              <div className="p-3 rounded bg-dark border border-danger border-opacity-25">
                <div className="d-flex justify-content-between align-items-center mb-1">
                  <span className="fw-semibold text-danger">Advance-Fee / Liquidity Lock Pattern</span>
                  <span className="badge badge-anomaly-high">High Risk</span>
                </div>
                <p className="text-secondary small mb-0">
                  Suspect requested an additional payment ($900) under the guise of an unverified "regulatory withdrawal fee". Classic indicator of an unrecoverable pig-butchering/investment trap.
                </p>
              </div>
            </div>

            <div className="col-12">
              <div className="p-3 rounded bg-dark border border-warning border-opacity-25">
                <div className="d-flex justify-content-between align-items-center mb-1">
                  <span className="fw-semibold text-warning">Mismatched Domain & Entity Branding</span>
                  <span className="badge badge-anomaly-warning">Medium Risk</span>
                </div>
                <p className="text-secondary small mb-0">
                  Domain `apex-capital-trade.fake` was registered only 14 days prior to initial victim contact; impersonates legitimate licensed brokerage.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Entity Relationship Map Card */}
      <div className="card shield-card">
        <div className="card-header bg-transparent border-secondary border-opacity-25 py-3">
          <h5 className="text-white mb-0">
            <i className="bi bi-diagram-3 text-info me-2"></i>
            Identified Suspect Identifiers & Relationships
          </h5>
        </div>
        <div className="table-responsive">
          <table className="table table-dark table-hover mb-0 align-middle">
            <thead>
              <tr className="text-secondary small border-secondary border-opacity-25">
                <th scope="col" className="ps-3">Entity Type</th>
                <th scope="col">Extracted Identifier</th>
                <th scope="col">Role / Platform</th>
                <th scope="col">Evidence Reference</th>
              </tr>
            </thead>
            <tbody>
              <tr className="border-secondary border-opacity-25">
                <td className="ps-3">
                  <span className="badge bg-secondary bg-opacity-25 text-info">Crypto Wallet</span>
                </td>
                <td className="font-mono text-light">TL5u8v778Fj3s8k9Lp199Xz</td>
                <td>Destination Deposit Address (TRC20)</td>
                <td className="font-mono text-secondary small">USDT_Binance_Transfer_Proof.pdf</td>
              </tr>
              <tr className="border-secondary border-opacity-25">
                <td className="ps-3">
                  <span className="badge bg-secondary bg-opacity-25 text-info">Phone Number</span>
                </td>
                <td className="font-mono text-light">+44 7911 123456</td>
                <td>Suspect Recruiter (WhatsApp)</td>
                <td className="font-mono text-secondary small">WhatsApp_Chat_Export_Scammer.txt</td>
              </tr>
              <tr className="border-secondary border-opacity-25">
                <td className="ps-3">
                  <span className="badge bg-secondary bg-opacity-25 text-info">Phishing Domain</span>
                </td>
                <td className="font-mono text-light">apex-capital-trade.fake</td>
                <td>Fake Trading Interface Portal</td>
                <td className="font-mono text-secondary small">Telegram_Investment_Group_Screenshot.png</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
