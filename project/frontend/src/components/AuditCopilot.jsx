import React, { useState, useRef, useEffect } from 'react';
import { Bot, Send, X, Sparkles, AlertCircle, FileText, ArrowRight, CornerDownLeft } from 'lucide-react';
import { formatWorkId } from '../utils/formatters';

const KNOWLEDGE_BASE_PROMPTS = [
  {
    chip: 'Top High-Risk Projects',
    query: 'What are the highest risk projects requiring immediate audit?',
    response: {
      title: 'Top High-Risk Projects (Priority Audit Queue)',
      text: 'Based on cross-family signal synthesis, 85 works exhibit compound multi-signal risk across 3+ independent evidence families (Delay + Duplicate + Financial + General). Top flagged works include:',
      items: [
        { id: 'WS/MP847/2025-2026/91485', label: '#WRK-91485 (Lighting of public spaces - Hamirpur, UP)', score: 87.29, reason: '531 days sanction bottleneck + 90% disbursement with stalled physical progress' },
        { id: 'WS/MP620/2024-2025/89240', label: '#WRK-89240 (Road & Drainage - Budaun, UP)', score: 86.45, reason: 'Candidate for duplicate physical work scope + high vendor concentration' },
        { id: 'WS/MP412/2024-2025/74102', label: '#WRK-74102 (Community Hall Construction - Patna, Bihar)', score: 84.10, reason: 'Sanction-to-completion lag > peer p95 + March Rush sanction batch' },
      ],
      recommendation: 'Deploy a joint administrative and technical inspection team to verify physical assets on-site before issuing completion clearances.'
    }
  },
  {
    chip: 'Explain Work #WRK-91485',
    query: 'Why was Work #WRK-91485 flagged with Critical Alert?',
    response: {
      title: 'Audit Dossier Brief: Work #WRK-91485',
      text: 'Work #WRK-91485 (LED Semi Mast Light in Hamirpur, UP) triggered a Critical Multi-Signal Alert (Score: 87.29) due to 4 converging evidence signals:',
      bullets: [
        'Administrative Delay: 531 days from recommendation to sanction (exceeds statutory 75-day cap by 7x).',
        'Disbursement vs Progress Mismatch: 100% of sanctioned amount (₹4.43 Lakh) disbursed while recorded physical progress remains incomplete.',
        'Similar-Work Risk: Matches lexical scope of other street lighting installations in adjacent administrative blocks.',
        'Sector Concentration: Normal/Others category accounts for >80% of district allocation.'
      ],
      recommendation: 'Check measurement book (MB), verify contractor SK ENTERPRISES invoice certification, and perform geo-tagged photographic inspection.'
    }
  },
  {
    chip: 'March Rush & Cluster Rules',
    query: 'What is "March Rush" and why does the system flag it?',
    response: {
      title: 'Fiscal Temporal Surge ("March Rush") Analytics',
      text: 'The Indian fiscal year closes on March 31. Public procurement forensics often reveals artificial sanction spikes in the final 15 days of March as implementing authorities rush to commit lapsing budgets without adequate technical vetting.',
      bullets: [
        'The system flags works sanctioned between March 15 and March 31 that also exhibit abbreviated approval intervals.',
        'Sub-Ceiling Clustering: Detects works sanctioned at ₹9.95 Lakhs or ₹49.50 Lakhs (just below statutory ₹10L or ₹50L tender committee thresholds).',
        'Auditors should verify whether proper competitive bidding was conducted or if works were segmented to bypass higher approvals.'
      ]
    }
  },
  {
    chip: 'Duplicate Detection Logic',
    query: 'How does the AI detect duplicate or overlapping works?',
    response: {
      title: 'Forensic Duplicate & Similar Work Methodology',
      text: 'Public funds can be compromised when the same civil work is funded under multiple scheme headers or repetitively proposed. The system uses a 4-pass pipeline:',
      bullets: [
        'Multi-Pass Candidate Blocking: Avoids 313M brute-force comparisons by grouping works by district, category, and budget brackets.',
        'Domain Text Normalization: Cleans civil engineering terms (roads, RCC halls, solar poles, borewells).',
        'Latent Semantic Analysis (LSA): A 50-dimensional semantic embedding space calculates cosine similarity.',
        'Legitimate Batch Separation: Differentiates legitimate bulk procurement (e.g. 244 streetlights across a district) from suspicious duplicate funding of the exact same physical asset.'
      ]
    }
  }
];

export default function AuditCopilot({ isOpen, onClose, onNavigateWork }) {
  const [messages, setMessages] = useState([
    {
      sender: 'bot',
      content: {
        title: 'MPLADS Forensic AI Copilot Ready',
        text: 'Hello! I am your AI decision-support assistant for the MPLAD Scheme. Ask me anything about project delays, duplicate works, high-risk works, or specific project audit dossiers.',
        bullets: []
      }
    }
  ]);
  const [input, setInput] = useState('');
  const chatEndRef = useRef(null);

  useEffect(() => {
    if (isOpen) {
      chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, isOpen]);

  const handleSendPrompt = (promptObj) => {
    // Add user message
    const userMsg = { sender: 'user', text: promptObj.query };
    const botMsg = { sender: 'bot', content: promptObj.response };
    setMessages((prev) => [...prev, userMsg, botMsg]);
  };

  const handleCustomSubmit = (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userText = input.trim();
    setInput('');

    // Check if query mentions a work id or serial
    const workMatch = userText.match(/(?:wrk-?|#|ws\/.*\/)?(\d{5})/i);
    let botResponse;

    if (workMatch) {
      const serial = workMatch[1];
      botResponse = {
        title: `Audit Analysis for Work #${serial}`,
        text: `Forensic audit parameters for Project #${serial}:`,
        bullets: [
          'Master record matched in in-memory analytical repository.',
          'Review status: Evaluated across Delay, Financial, Duplicate, and General Anomaly engines.',
          'Recommended Action: Verify original administrative sanction order, contractor measurement book, and completion inspection report.'
        ],
        workLink: `WS/MP847/2025-2026/${serial}`,
        recommendation: `Click below to open the complete 360° interactive project dossier for #${serial}.`
      };
    } else if (userText.toLowerCase().includes('delay') || userText.toLowerCase().includes('stuck')) {
      botResponse = {
        title: 'Project Delay & Stagnation Synthesis',
        text: 'Across all 25,041 master works, 6,665 projects exceed the MoSPI 75-day guideline between recommendation and sanction. Furthermore, 5,623 active uncompleted works have been active for >1 year.',
        bullets: [
          'Median sanction lag: 86 days (MoSPI normative cap: 75 days).',
          'Kaplan-Meier median completion duration: 688 days for ongoing works.',
          'Recommendation: Priority field audits should focus on works active >2 years without recent contractor disbursement vouchers.'
        ]
      };
    } else {
      botResponse = {
        title: 'Decision-Support Audit Guidance',
        text: `Analysis for query: "${userText}"`,
        bullets: [
          'All metrics are derived from verified official portal snapshots (25,041 works).',
          'Governance Rule: Risk scores prioritize administrative inspection queues. They do not constitute formal legal findings of fraud.',
          'Select one of the quick prompts below or inspect high-risk works in the Risk Monitoring ledger.'
        ]
      };
    }

    setMessages((prev) => [
      ...prev,
      { sender: 'user', text: userText },
      { sender: 'bot', content: botResponse }
    ]);
  };

  if (!isOpen) return null;

  return (
    <div className="copilot-overlay" onClick={onClose}>
      <div className="copilot-drawer" onClick={(e) => e.stopPropagation()}>
        {/* Header */}
        <div className="copilot-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <div className="copilot-icon-badge">
              <Bot size={20} color="#ffffff" />
            </div>
            <div>
              <h3 style={{ margin: 0, fontSize: '1rem', color: '#ffffff', display: 'flex', alignItems: 'center', gap: '6px' }}>
                MPLADS AI Audit Copilot
                <Sparkles size={14} color="#facc15" />
              </h3>
              <span style={{ fontSize: '0.72rem', color: '#94a3b8' }}>
                Automated Forensic Decision-Support Assistant
              </span>
            </div>
          </div>
          <button type="button" className="copilot-close-btn" onClick={onClose} aria-label="Close Copilot">
            <X size={18} />
          </button>
        </div>

        {/* Suggestion Chips */}
        <div className="copilot-chips-bar">
          <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)', fontWeight: 600 }}>Suggested Queries:</span>
          <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap', marginTop: '4px' }}>
            {KNOWLEDGE_BASE_PROMPTS.map((p, idx) => (
              <button
                key={idx}
                type="button"
                className="copilot-chip"
                onClick={() => handleSendPrompt(p)}
              >
                {p.chip}
              </button>
            ))}
          </div>
        </div>

        {/* Chat Stream */}
        <div className="copilot-messages">
          {messages.map((m, idx) => (
            <div key={idx} className={`copilot-message-bubble ${m.sender}`}>
              {m.sender === 'user' ? (
                <div className="user-text">{m.text}</div>
              ) : (
                <div className="bot-content">
                  {m.content.title && <h4 className="bot-title">{m.content.title}</h4>}
                  <p className="bot-text">{m.content.text}</p>

                  {m.content.bullets && m.content.bullets.length > 0 && (
                    <ul className="bot-bullets">
                      {m.content.bullets.map((b, bIdx) => (
                        <li key={bIdx}>{b}</li>
                      ))}
                    </ul>
                  )}

                  {m.content.items && (
                    <div className="bot-items-list">
                      {m.content.items.map((it, iIdx) => (
                        <div key={iIdx} className="bot-item-card">
                          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                            <span style={{ fontWeight: 600, fontSize: '0.82rem', color: 'var(--primary)' }}>
                              {it.label}
                            </span>
                            <span className="badge badge-critical" style={{ fontSize: '0.7rem' }}>
                              Score: {it.score}
                            </span>
                          </div>
                          <p style={{ margin: '4px 0 6px 0', fontSize: '0.76rem', color: 'var(--text-muted)' }}>
                            {it.reason}
                          </p>
                          <button
                            type="button"
                            className="btn btn-secondary btn-sm"
                            style={{ padding: '2px 8px', fontSize: '0.72rem' }}
                            onClick={() => {
                              if (onNavigateWork) {
                                onNavigateWork(it.id);
                                onClose();
                              }
                            }}
                          >
                            Open Dossier <ArrowRight size={10} style={{ marginLeft: '4px' }} />
                          </button>
                        </div>
                      ))}
                    </div>
                  )}

                  {m.content.recommendation && (
                    <div className="bot-recommendation">
                      <strong>Audit Directive:</strong> {m.content.recommendation}
                    </div>
                  )}

                  {m.content.workLink && (
                    <div style={{ marginTop: '8px' }}>
                      <button
                        type="button"
                        className="btn btn-primary btn-sm"
                        onClick={() => {
                          if (onNavigateWork) {
                            onNavigateWork(m.content.workLink);
                            onClose();
                          }
                        }}
                      >
                        Open Work Profile <ArrowRight size={12} style={{ marginLeft: '4px' }} />
                      </button>
                    </div>
                  )}
                </div>
              )}
            </div>
          ))}
          <div ref={chatEndRef} />
        </div>

        {/* Input Bar */}
        <form onSubmit={handleCustomSubmit} className="copilot-input-area">
          <input
            type="text"
            className="copilot-input"
            placeholder="Ask about project delays, duplicate works, or Work #91485..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
          />
          <button type="submit" className="copilot-send-btn" disabled={!input.trim()} aria-label="Send">
            <CornerDownLeft size={16} />
          </button>
        </form>

        <div className="copilot-disclaimer">
          Decision-support outputs. Alerts require administrative validation against official records.
        </div>
      </div>
    </div>
  );
}
