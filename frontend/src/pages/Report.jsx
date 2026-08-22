import React, { useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { formatCurrency } from '../utils/formatters';

export default function Report() {
  const { id } = useParams();
  const [agencyFormat, setAgencyFormat] = useState('general_cybercrime');
  const [downloading, setDownloading] = useState(false);

  const handleDownload = () => {
    setDownloading(true);
    setTimeout(() => {
      setDownloading(false);
      window.print();
    }, 500);
  };

  return (
    <div>
      {/* Top Header */}
      <div className="d-flex flex-column flex-md-row justify-content-between align-items-md-center gap-3 mb-4 d-print-none">
        <div>
          <div className="d-flex align-items-center gap-2 mb-1">
            <Link to={`/cases/${id}`} className="text-secondary text-decoration-none small">
              <i className="bi bi-arrow-left me-1"></i> Back to Case Details
            </Link>
            <span className="text-secondary">•</span>
            <span className="badge bg-dark border border-secondary text-secondary font-mono small">{id}</span>
          </div>
          <h2 className="fw-bold text-white mb-0">Police-Ready Fraud Investigation Dossier</h2>
        </div>

        <div className="d-flex align-items-center gap-2">
          <select
            className="form-select form-select-sm bg-dark text-light border-secondary border-opacity-25"
            value={agencyFormat}
            onChange={(e) => setAgencyFormat(e.target.value)}
          >
            <option value="general_cybercrime">General Cybercrime Division Format</option>
            <option value="ic3">FBI / IC3 Complaint Format</option>
            <option value="local_police">Local Law Enforcement Incident Report</option>
          </select>
          <button
            onClick={handleDownload}
            disabled={downloading}
            className="btn btn-info text-dark fw-semibold text-nowrap"
          >
            <i className="bi bi-printer me-1"></i> Export / Print PDF
          </button>
        </div>
      </div>

      {/* Structured Report Preview */}
      <div className="card shield-card p-4 p-md-5 mb-5">
        {/* Document Header */}
        <div className="border-bottom border-secondary border-opacity-50 pb-4 mb-4">
          <div className="d-flex justify-content-between align-items-start">
            <div>
              <div className="d-flex align-items-center gap-2 mb-2">
                <i className="bi bi-shield-lock-fill text-info fs-3"></i>
                <span className="fs-4 fw-bold text-white">EVIDENCEIQ INCIDENT DOSSIER</span>
              </div>
              <p className="text-secondary small mb-0">
                Official Law Enforcement & Financial Institution Evidence Package
              </p>
            </div>
            <div className="text-end font-mono small text-secondary">
              <div><strong>CASE REF:</strong> {id}</div>
              <div><strong>REPORT ID:</strong> RPT-2026-0819-01</div>
              <div><strong>GENERATED:</strong> 2026-08-19 23:00 UTC</div>
            </div>
          </div>
        </div>

        {/* Section 1: Executive Summary */}
        <div className="mb-4">
          <h5 className="text-info fw-bold text-uppercase border-bottom border-secondary border-opacity-25 pb-2 mb-3">
            1. Executive Incident Summary
          </h5>
          <table className="table table-dark table-sm mb-0">
            <tbody>
              <tr>
                <td className="text-secondary" style={{ width: '220px' }}>Incident Classification:</td>
                <td className="text-light fw-medium">Online Cryptocurrency Investment Fraud / Advance-Fee Scam</td>
              </tr>
              <tr>
                <td className="text-secondary">Total Verified Loss:</td>
                <td className="text-danger fw-bold">{formatCurrency(4500.0, 'USD')} (4,500 USDT)</td>
              </tr>
              <tr>
                <td className="text-secondary">Incident Timeframe:</td>
                <td className="text-light">2026-08-01 to 2026-08-10</td>
              </tr>
              <tr>
                <td className="text-secondary">Primary Platforms:</td>
                <td className="text-light">WhatsApp, Telegram, Web Trading Portal, TRON (TRC20) Network</td>
              </tr>
            </tbody>
          </table>
        </div>

        {/* Section 2: Suspect & Entity Identifiers */}
        <div className="mb-4">
          <h5 className="text-info fw-bold text-uppercase border-bottom border-secondary border-opacity-25 pb-2 mb-3">
            2. Suspect Identifiers & Digital Footprint
          </h5>
          <table className="table table-dark table-sm align-middle mb-0">
            <thead>
              <tr className="text-secondary small">
                <th>Entity Type</th>
                <th>Identifier Value</th>
                <th>Service / Network</th>
                <th>Associated Role</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><span className="badge bg-secondary bg-opacity-25 text-light">Phone / WhatsApp</span></td>
                <td className="font-mono text-light">+44 7911 123456</td>
                <td>WhatsApp Messenger</td>
                <td>Primary Recruiter / Impersonator</td>
              </tr>
              <tr>
                <td><span className="badge bg-secondary bg-opacity-25 text-light">Crypto Address</span></td>
                <td className="font-mono text-light">TL5u8v778Fj3s8k9Lp199Xz</td>
                <td>TRON (TRC20 - Tether USDT)</td>
                <td>Destination Deposit Wallet</td>
              </tr>
              <tr>
                <td><span className="badge bg-secondary bg-opacity-25 text-light">Domain / URL</span></td>
                <td className="font-mono text-light">hxxps://apex-capital-trade.fake</td>
                <td>Namecheap DNS (Registered 2026-07-18)</td>
                <td>Phishing Portal Interface</td>
              </tr>
            </tbody>
          </table>
        </div>

        {/* Section 3: Evidence Inventory with SHA-256 Hashes */}
        <div className="mb-4">
          <h5 className="text-info fw-bold text-uppercase border-bottom border-secondary border-opacity-25 pb-2 mb-3">
            3. Chain of Custody & Evidence Inventory
          </h5>
          <table className="table table-dark table-sm align-middle mb-0">
            <thead>
              <tr className="text-secondary small">
                <th>Evidence ID</th>
                <th>File Name</th>
                <th>Format</th>
                <th>SHA-256 Cryptographic Hash</th>
              </tr>
            </thead>
            <tbody className="font-mono small">
              <tr>
                <td className="text-secondary">EVI-101</td>
                <td className="text-light">WhatsApp_Chat_Export_Scammer.txt</td>
                <td>TXT</td>
                <td className="text-secondary">a1b2c3d4e5f67890123456789abcdef0123456789abcdef0123456789abcdef0</td>
              </tr>
              <tr>
                <td className="text-secondary">EVI-102</td>
                <td className="text-light">USDT_Binance_Transfer_Proof.pdf</td>
                <td>PDF</td>
                <td className="text-secondary">f0e1d2c3b4a59876543210fedcba9876543210fedcba9876543210fedcba9876</td>
              </tr>
              <tr>
                <td className="text-secondary">EVI-103</td>
                <td className="text-light">Telegram_Investment_Group_Screenshot.png</td>
                <td>PNG</td>
                <td className="text-secondary">789abcdef0123456789abcdef0123456789abcdef0123456789abcdef01234567</td>
              </tr>
            </tbody>
          </table>
        </div>

        {/* Section 4: Declaration & Sign-off */}
        <div className="mt-5 pt-3 border-top border-secondary border-opacity-25">
          <p className="text-secondary small mb-4">
            I hereby certify that the digital evidence items and communications referenced above represent true and accurate records of the fraudulent incident to the best of my knowledge.
          </p>
          <div className="row pt-4">
            <div className="col-6">
              <div className="border-bottom border-secondary border-opacity-50 pb-2 mb-1" style={{ maxWidth: '250px' }}></div>
              <span className="text-secondary small">Complainant / Victim Signature</span>
            </div>
            <div className="col-6 text-end">
              <div className="border-bottom border-secondary border-opacity-50 pb-2 mb-1 ms-auto" style={{ maxWidth: '150px' }}></div>
              <span className="text-secondary small">Date (YYYY-MM-DD)</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
