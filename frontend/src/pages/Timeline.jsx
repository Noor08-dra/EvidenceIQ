import React, { useState } from 'react';
import { useParams, Link } from 'react-router-dom';

export default function Timeline() {
  const { id } = useParams();

  const [events] = useState([
    {
      id: 'evt-1',
      date: '2026-08-01 09:14 AM',
      actor: 'Suspect (+44 7911 123456)',
      platform: 'WhatsApp',
      title: 'Initial Contact & Invitation',
      description: 'Suspect sent unsolicited invitation claiming to represent Global Asset Growth Fund with guaranteed 25% weekly returns.',
      evidence_ref: 'WhatsApp_Chat_Export_Scammer.txt',
    },
    {
      id: 'evt-2',
      date: '2026-08-03 02:30 PM',
      actor: 'Victim',
      platform: 'Telegram / Web',
      title: 'Platform Registration',
      description: 'Victim registered account on fraudulent trading portal (hxxps://apex-capital-trade.fake).',
      evidence_ref: 'Telegram_Investment_Group_Screenshot.png',
    },
    {
      id: 'evt-3',
      date: '2026-08-05 11:45 AM',
      actor: 'Victim -> Suspect Wallet',
      platform: 'Binance / Tron Network',
      title: 'Initial Deposit (4,500 USDT)',
      description: 'Transfer of 4,500 USDT executed to wallet address TL5u8...99Xz as instructed by suspect.',
      evidence_ref: 'USDT_Binance_Transfer_Proof.pdf',
    },
    {
      id: 'evt-4',
      date: '2026-08-10 04:00 PM',
      actor: 'Suspect',
      platform: 'WhatsApp',
      title: 'Withdrawal Lock & Extortion Demand',
      description: 'Suspect demanded an additional 20% "liquidity release tax" ($900) before any funds could be withdrawn.',
      evidence_ref: 'WhatsApp_Chat_Export_Scammer.txt',
    },
  ]);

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
          <h2 className="fw-bold text-white mb-0">Reconstructed Incident Timeline</h2>
        </div>

        <div className="d-flex gap-2">
          <Link to={`/cases/${id}/analysis`} className="btn btn-info text-dark fw-semibold">
            <i className="bi bi-cpu me-1"></i> Run Pattern Analysis
          </Link>
        </div>
      </div>

      {/* Timeline Container */}
      <div className="card shield-card p-4 p-md-5">
        <div className="mb-4">
          <h5 className="text-white mb-1">Chronological Sequence of Events</h5>
          <p className="text-secondary small">
            Timeline automatically compiled from parsed evidence artifacts, message logs, and transaction timestamps.
          </p>
        </div>

        <div className="timeline-container">
          {events.map((evt) => (
            <div key={evt.id} className="timeline-stem mb-4 pb-2">
              <div className="timeline-dot"></div>
              <div className="card shield-card p-3 ms-2">
                <div className="d-flex flex-wrap justify-content-between align-items-start gap-2 mb-2">
                  <div>
                    <span className="badge bg-dark border border-info border-opacity-25 text-info font-mono small me-2">
                      <i className="bi bi-calendar3 me-1"></i> {evt.date}
                    </span>
                    <span className="badge bg-secondary bg-opacity-25 text-light me-2">
                      <i className="bi bi-chat-square-dots me-1"></i> {evt.platform}
                    </span>
                  </div>
                  <span className="text-secondary small font-mono">
                    <i className="bi bi-person-badge me-1"></i> {evt.actor}
                  </span>
                </div>

                <h6 className="text-white fw-bold mb-1">{evt.title}</h6>
                <p className="text-secondary small mb-2">{evt.description}</p>

                <div className="pt-2 border-top border-secondary border-opacity-25 d-flex align-items-center gap-2">
                  <i className="bi bi-paperclip text-info small"></i>
                  <span className="small text-info font-mono">{evt.evidence_ref}</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
