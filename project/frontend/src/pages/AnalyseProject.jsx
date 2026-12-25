import React, { useState } from 'react';
import { AlertTriangle, CheckCircle2, ClipboardPenLine, LoaderCircle } from 'lucide-react';
import { analyseProject } from '../api/projectAnalysis';

const initialForm = {
  project_name: '', district: '', sanctioned_amount: '', disbursed_amount: '',
  progress_percentage: '', months_since_start: '',
};

const formatRupees = (amount) => new Intl.NumberFormat('en-IN', {
  style: 'currency', currency: 'INR', maximumFractionDigits: 0,
}).format(amount);

export default function AnalyseProject() {
  const [form, setForm] = useState(initialForm);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const change = (event) => {
    setForm((current) => ({ ...current, [event.target.name]: event.target.value }));
    setError('');
  };

  const submit = async (event) => {
    event.preventDefault();
    setResult(null);
    setError('');
    if (Object.values(form).some((value) => !String(value).trim())) {
      setError('Please fill in all required fields.');
      return;
    }
    const payload = {
      ...form,
      project_name: form.project_name.trim(),
      district: form.district.trim(),
      sanctioned_amount: Number(form.sanctioned_amount),
      disbursed_amount: Number(form.disbursed_amount),
      progress_percentage: Number(form.progress_percentage),
      months_since_start: Number(form.months_since_start),
    };
    if (!payload.project_name || !payload.district || Object.values(payload).some((value) => value === '' || (typeof value === 'number' && !Number.isFinite(value)))) {
      setError('Please fill in all fields with valid numbers for amount, progress, and months.');
      return;
    }
    if (payload.sanctioned_amount <= 0 || payload.disbursed_amount < 0 || payload.disbursed_amount > payload.sanctioned_amount) {
      setError('Sanctioned amount must be greater than zero, and disbursed amount must not exceed sanctioned amount.');
      return;
    }
    if (payload.progress_percentage < 0 || payload.progress_percentage > 100 || !Number.isInteger(payload.months_since_start) || payload.months_since_start < 0) {
      setError('Progress must be between 0% and 100%, and months since start must be a non-negative integer.');
      return;
    }
    setLoading(true);
    try {
      setResult(await analyseProject(payload));
    } catch (requestError) {
      setError(requestError.message || 'Unable to complete analysis. Please verify the backend API service is running.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="project-analysis-page">
      <div className="page-header">
        <h1 className="page-title"><ClipboardPenLine size={26} color="var(--primary-700)" /> Analyse a Project</h1>
        <p className="page-description">Enter project details to screen against operational rules and evaluate potential risk signals with audit explanations.</p>
      </div>

      <div className="project-analysis-intro" role="note">
        <strong>User-entered details · Rule-based screening</strong>
      </div>

      <div className="project-analysis-grid">
        <form className="card project-analysis-form" onSubmit={submit} noValidate>
          <h2 className="card-title">Project information</h2>
          <label className="analysis-field analysis-field-wide">
            <span>Project name</span>
            <input name="project_name" value={form.project_name} onChange={change} required minLength={2} maxLength={200} placeholder="e.g. Village drinking water facility" />
          </label>
          <label className="analysis-field analysis-field-wide">
            <span>District</span>
            <input name="district" value={form.district} onChange={change} required minLength={2} maxLength={120} placeholder="e.g. Madurai" />
          </label>
          <label className="analysis-field">
            <span>Sanctioned amount (₹)</span>
            <input name="sanctioned_amount" type="number" min="0.01" step="0.01" value={form.sanctioned_amount} onChange={change} required placeholder="500000" />
          </label>
          <label className="analysis-field">
            <span>Disbursed amount (₹)</span>
            <input name="disbursed_amount" type="number" min="0" step="0.01" value={form.disbursed_amount} onChange={change} required placeholder="150000" />
          </label>
          <label className="analysis-field">
            <span>Work progress (%)</span>
            <input name="progress_percentage" type="number" min="0" max="100" step="0.1" value={form.progress_percentage} onChange={change} required placeholder="30" />
          </label>
          <label className="analysis-field">
            <span>Months since start</span>
            <input name="months_since_start" type="number" min="0" max="600" step="1" value={form.months_since_start} onChange={change} required placeholder="8" />
          </label>

          {error && <p className="analysis-error" role="alert">{error}</p>}
          <div className="analysis-actions">
            <button className="btn btn-primary" type="submit" disabled={loading}>
              {loading ? <><LoaderCircle size={16} className="spinner-icon" /> Analysing...</> : 'Analyse project'}
            </button>
            <button className="btn btn-secondary" type="button" onClick={() => { setForm(initialForm); setResult(null); setError(''); }}>Clear form</button>
          </div>
        </form>

        <section className="card analysis-result" aria-live="polite">
          <h2 className="card-title">Screening result</h2>
          {!result && !loading && <p className="analysis-empty">Submit project details to view screening results and triggered signal reasons here.</p>}
          {loading && <p className="analysis-empty">Evaluating entered project parameters...</p>}
          {result && <>
            <div className={`analysis-status ${result.signals.length ? 'has-signals' : 'clear-signals'}`}>
              {result.signals.length ? <AlertTriangle size={20} /> : <CheckCircle2 size={20} />}
              <div><strong>{result.status}</strong><span>{result.summary}</span></div>
            </div>
            <div className="analysis-project-meta"><strong>{result.project_name}</strong><span>{result.district} · {result.months_since_start} months</span></div>
            <div className="analysis-metrics">
              <div><span>Sanctioned</span><strong>{formatRupees(result.sanctioned_amount)}</strong></div>
              <div><span>Disbursed ({result.disbursed_percentage}%)</span><strong>{formatRupees(result.disbursed_amount)}</strong></div>
              <div><span>Remaining</span><strong>{formatRupees(result.remaining_amount)}</strong></div>
              <div><span>Reported progress</span><strong>{result.progress_percentage}%</strong></div>
            </div>
            <div className="analysis-signal-list">
              <h3>Signals and reasons</h3>
              {result.signals.length === 0 ? <p>No configured warning signal triggered for these entered values.</p> : result.signals.map((signal) => (
                <article className="analysis-signal" key={signal.code}>
                  <strong>{signal.title}</strong><p>{signal.explanation}</p>
                </article>
              ))}
            </div>
            <details className="analysis-rules"><summary>Rules used in this screening</summary><ul>{result.rules_applied.map((rule) => <li key={rule}>{rule}</li>)}</ul></details>
            <p className="analysis-disclaimer">{result.disclaimer}</p>
          </>}
        </section>
      </div>
    </div>
  );
}

