/**
 * Automated Frontend Integration & Verification Suite for Phase 4B
 * Tests all 18 verification points required by prompt.
 */

import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const API_BASE = 'http://127.0.0.1:8000';
const REAL_WORK_ID = 'WS/MP847/2025-2026/91485';
const REAL_ALERT_ID = 'ALT_010001';

async function fetchJson(endpoint) {
  const res = await fetch(`${API_BASE}${endpoint}`);
  if (!res.ok) {
    throw new Error(`HTTP ${res.status}: ${res.statusText}`);
  }
  return await res.json();
}

const tests = [
  {
    name: '1. Production Build Verification',
    run: async () => {
      const distIndex = path.join(__dirname, 'dist', 'index.html');
      if (!fs.existsSync(distIndex)) throw new Error('dist/index.html missing');
      const html = fs.readFileSync(distIndex, 'utf-8');
      if (!html.includes('MPLADS AI Monitoring')) throw new Error('Title missing in dist/index.html');
      return 'dist/index.html verified and valid';
    }
  },
  {
    name: '2. Executive Dashboard Overview API',
    run: async () => {
      const data = await fetchJson('/api/summary/overview');
      if (data.total_works !== 25041) throw new Error(`Expected 25041 works, got ${data.total_works}`);
      if (data.total_alerts !== 16849) throw new Error(`Expected 16849 alerts, got ${data.total_alerts}`);
      return `Loaded overview: ${data.total_works} works, ${data.total_alerts} alerts`;
    }
  },
  {
    name: '3. KPI Cards Data Validation',
    run: async () => {
      const data = await fetchJson('/api/summary/overview');
      if (data.critical_works !== 85) throw new Error(`Expected 85 critical works, got ${data.critical_works}`);
      if (data.priority_queue_size !== 500) throw new Error(`Expected priority queue size 500, got ${data.priority_queue_size}`);
      if (data.insufficient_evidence_works !== 8192) throw new Error(`Expected 8192 insufficient works, got ${data.insufficient_evidence_works}`);
      return `KPI checks passed: Critical=${data.critical_works}, Priority=${data.priority_queue_size}, Insufficient=${data.insufficient_evidence_works}`;
    }
  },
  {
    name: '4. Risk Monitoring Table Load',
    run: async () => {
      const data = await fetchJson('/api/works?page=1&page_size=10');
      if (!data.items || data.items.length !== 10) throw new Error(`Expected 10 items, got ${data.items?.length}`);
      if (data.total !== 25041) throw new Error(`Expected total 25041, got ${data.total}`);
      return `Loaded page 1: 10 items from ${data.total} total`;
    }
  },
  {
    name: '5. Risk Table Server-Side Filtering',
    run: async () => {
      const data = await fetchJson('/api/works?state=HIMACHAL%20PRADESH&risk_tier=CRITICAL_REVIEW&page=1&page_size=5');
      if (!data.items || data.items.length === 0) throw new Error('Filter returned 0 items');
      data.items.forEach(item => {
        if (!item.state.toUpperCase().includes('HIMACHAL')) throw new Error(`State mismatch: ${item.state}`);
        if (item.risk_tier !== 'CRITICAL_REVIEW') throw new Error(`Tier mismatch: ${item.risk_tier}`);
      });
      return `Filtered successfully: ${data.total} matching critical works in HP`;
    }
  },
  {
    name: '6. Alert Center List Load',
    run: async () => {
      const data = await fetchJson('/api/alerts?page=1&page_size=10');
      if (!data.items || data.items.length !== 10) throw new Error(`Expected 10 alerts, got ${data.items?.length}`);
      if (data.total !== 16849) throw new Error(`Expected total alerts 16849, got ${data.total}`);
      return `Loaded page 1: 10 alerts from ${data.total} total`;
    }
  },
  {
    name: '7. Alert Detail Load (Real Alert ID)',
    run: async () => {
      const data = await fetchJson(`/api/alerts/${REAL_ALERT_ID}`);
      if (data.alert_id !== REAL_ALERT_ID) throw new Error(`Alert ID mismatch: ${data.alert_id}`);
      if (!data.why_flagged) throw new Error('Missing why_flagged narrative');
      return `Loaded detail for ${REAL_ALERT_ID}: ${data.alert_type} (${data.alert_severity})`;
    }
  },
  {
    name: '8. Alert Empirical Evidence Load (Real Alert ID)',
    run: async () => {
      const data = await fetchJson(`/api/alerts/${REAL_ALERT_ID}/evidence`);
      if (!Array.isArray(data) || data.length === 0) throw new Error('Empty evidence array');
      const item = data[0];
      if (!item.signal_name || !item.observed_value) throw new Error('Evidence item missing fields');
      return `Loaded ${data.length} evidence items: first=${item.signal_name} (observed=${item.observed_value})`;
    }
  },
  {
    name: '9. Alert Actions Load (Real Alert ID)',
    run: async () => {
      const data = await fetchJson(`/api/alerts/${REAL_ALERT_ID}/actions`);
      if (!Array.isArray(data) || data.length === 0) throw new Error('Empty actions array');
      const item = data[0];
      if (!item.action_description || !item.target_authority) throw new Error('Action item missing fields');
      return `Loaded ${data.length} action items: authority=${item.target_authority}`;
    }
  },
  {
    name: '10. Work 360° Dossier Load (Real Work ID)',
    run: async () => {
      const data = await fetchJson(`/api/works/${REAL_WORK_ID}`);
      if (data.work_id !== REAL_WORK_ID) throw new Error(`Work ID mismatch: ${data.work_id}`);
      if (!data.basic_info || !data.financial_info || !data.lifecycle_info || !data.risk_info) {
        throw new Error('Dossier missing essential section models');
      }
      return `Loaded 360° dossier: ${data.basic_info.work_title.substring(0, 40)}... (Score=${data.risk_info.composite_risk_score})`;
    }
  },
  {
    name: '11. Global Search Functionality',
    run: async () => {
      const data = await fetchJson('/api/search?q=Hamirpur&limit=5');
      if (data.total_works_found === 0) throw new Error('Search found 0 works');
      return `Search "Hamirpur": ${data.total_works_found} works, ${data.total_alerts_found} alerts found`;
    }
  },
  {
    name: '12. State Summaries Load',
    run: async () => {
      const data = await fetchJson('/api/summary/states');
      if (!Array.isArray(data) || data.length !== 32) throw new Error(`Expected 32 states, got ${data.length}`);
      return `Loaded ${data.length} states/UTs: top=${data[0].state} (${data[0].total_alerts} alerts)`;
    }
  },
  {
    name: '13. District Drill-down Filtering',
    run: async () => {
      const data = await fetchJson('/api/summary/districts?state=HIMACHAL%20PRADESH');
      if (!Array.isArray(data) || data.length === 0) throw new Error('Empty districts list for HP');
      return `Loaded ${data.length} districts for HP: e.g. ${data[0].district}`;
    }
  },
  {
    name: '14. Priority Review Queue',
    run: async () => {
      const data = await fetchJson('/api/priority/top?limit=5');
      if (!Array.isArray(data) || data.length !== 5) throw new Error(`Expected 5 items, got ${data.length}`);
      if (data[0].priority_rank !== 1) throw new Error(`Expected rank 1, got ${data[0].priority_rank}`);
      return `Top priority item: #${data[0].priority_rank} (${data[0].work_id}) Score=${data[0].risk_score}`;
    }
  },
  {
    name: '15. Governance Legal Disclaimer Verification',
    run: async () => {
      const data = await fetchJson('/api/summary/overview');
      if (!data.governance_note.includes('decision-support output')) {
        throw new Error('Missing statutory governance note in overview');
      }
      return 'Mandatory governance statement confirmed in API payload';
    }
  },
  {
    name: '16. Empty Results Handling',
    run: async () => {
      const data = await fetchJson('/api/works?state=NON_EXISTENT_STATE_XYZ');
      if (data.total !== 0 || data.items.length !== 0) throw new Error('Expected 0 results for non-existent state');
      return 'Empty response gracefully formatted with 0 items';
    }
  },
  {
    name: '17. Error 404 Handling Simulation',
    run: async () => {
      const res = await fetch(`${API_BASE}/api/works/NON_EXISTENT_WORK_ID_999`);
      if (res.status !== 404) throw new Error(`Expected status 404, got ${res.status}`);
      const errJson = await res.json();
      const errCode = errJson.error || errJson.error_code;
      if (!errCode) throw new Error('Error JSON missing error or error_code');
      return `Handled 404 correctly: error=${errCode}`;
    }
  },
  {
    name: '18. Source Code Governance Audit (Zero Accusatory Terms)',
    run: async () => {
      const forbidden = [
        'fraud_probability',
        'fraud_prediction',
        'confirmed_fraud',
        'guilty',
        'fraudulent',
        'fraud detected',
        'is_fraud'
      ];
      
      const srcDir = path.join(__dirname, 'src');
      let violations = [];

      function scan(dir) {
        const files = fs.readdirSync(dir);
        for (const file of files) {
          const fullPath = path.join(dir, file);
          const stat = fs.statSync(fullPath);
          if (stat.isDirectory()) {
            scan(fullPath);
          } else if (file.endsWith('.jsx') || file.endsWith('.js') || file.endsWith('.css')) {
            let content = fs.readFileSync(fullPath, 'utf-8');
            // Remove official statutory disclaimer sentence so legitimate disclaimer words (e.g. corruption) do not trigger false positive
            content = content.replace(/Alerts are not findings of fraud, corruption, misconduct/gi, '');
            content = content.replace(/fraud, corruption, or financial misconduct/gi, '');

            for (const word of forbidden) {
              if (content.toLowerCase().includes(word.toLowerCase())) {
                violations.push(`${file}: contains forbidden term "${word}"`);
              }
            }
            // Explicit check for 'corrupt' when not part of disclaimer
            if (/\bcorrupt\b/i.test(content)) {
              violations.push(`${file}: contains standalone accusatory term "corrupt"`);
            }
          }
        }
      }

      scan(srcDir);
      if (violations.length > 0) {
        throw new Error(`Governance violations detected:\n${violations.join('\n')}`);
      }
      return 'All frontend source files clean: 0 forbidden terms found';
    }
  }
];

async function runAll() {
  console.log('='.repeat(80));
  console.log('  STARTING PHASE 4B FRONTEND AUTOMATED INTEGRATION TESTS');
  console.log('='.repeat(80));

  let passed = 0;
  for (const t of tests) {
    process.stdout.write(`[TEST] ${t.name.padEnd(55)} ... `);
    try {
      const msg = await t.run();
      console.log(`\x1b[32mPASS\x1b[0m\n       ${msg}`);
      passed++;
    } catch (err) {
      console.log(`\x1b[31mFAIL\x1b[0m\n       Error: ${err.message}`);
    }
  }

  console.log('='.repeat(80));
  console.log(`SUMMARY: ${passed} / ${tests.length} Frontend Integration Tests PASSED.`);
  if (passed === tests.length) {
    console.log('\x1b[32m[SUCCESS] Phase 4B Frontend Integration Fully Verified!\x1b[0m');
    process.exit(0);
  } else {
    console.log('\x1b[31m[FAILED] Some tests failed.\x1b[0m');
    process.exit(1);
  }
}

runAll();
