import React from 'react';
import { Check, Clock, AlertCircle, Calendar } from 'lucide-react';

export default function WorkTimeline({ lifecycleInfo }) {
  if (!lifecycleInfo) {
    return <div style={{ color: 'var(--text-light)', fontStyle: 'italic' }}>Timeline information unavailable.</div>;
  }

  const {
    recommended_date,
    sanction_date,
    completion_date,
    current_work_status,
    days_to_sanction,
    days_to_completion,
    is_recommended,
    is_sanctioned,
    is_completed,
    delay_stagnation_indicators,
  } = lifecycleInfo;

  const stages = [
    {
      title: '1. Recommended',
      date: recommended_date || 'Date not recorded',
      isPassed: is_recommended,
      duration: null,
      status: is_recommended ? 'Recommended by MP' : 'Pending',
    },
    {
      title: '2. Sanctioned',
      date: sanction_date || (is_sanctioned ? 'Date not recorded' : 'Pending administrative sanction'),
      isPassed: is_sanctioned,
      duration: days_to_sanction !== null && days_to_sanction !== undefined ? `${days_to_sanction} days to sanction` : null,
      status: is_sanctioned ? 'Sanctioned by District Authority' : 'Pending sanction',
    },
    {
      title: '3. Execution / Progress',
      date: is_sanctioned ? (current_work_status || 'Under Execution') : 'Awaiting Sanction',
      isPassed: is_sanctioned,
      duration: delay_stagnation_indicators ? String(delay_stagnation_indicators) : null,
      status: current_work_status || 'In Progress',
    },
    {
      title: '4. Physical Completion',
      date: completion_date || (is_completed ? 'Date not recorded' : 'Pending completion milestone'),
      isPassed: is_completed,
      duration: days_to_completion !== null && days_to_completion !== undefined ? `${days_to_completion} days execution duration` : null,
      status: is_completed ? 'Completed on portal' : 'Not marked complete',
    },
  ];

  return (
    <div>
      <div className="timeline-container">
        {stages.map((stage, idx) => {
          let stepClass = 'timeline-step';
          if (stage.isPassed) stepClass += ' completed';
          else if (idx === 1 && !is_sanctioned) stepClass += ' active';

          return (
            <div key={idx} className={stepClass}>
              <div className="timeline-node">
                {stage.isPassed ? <Check size={18} /> : <Clock size={16} />}
              </div>
              <div className="timeline-title">{stage.title}</div>
              <div className="timeline-date">{stage.date}</div>
              {stage.duration && (
                <div className="timeline-duration">{stage.duration}</div>
              )}
            </div>
          );
        })}
      </div>

      {delay_stagnation_indicators && (
        <div style={{ 
          marginTop: '12px', 
          padding: '8px 12px', 
          backgroundColor: '#fffbeb', 
          borderRadius: 'var(--radius-md)', 
          fontSize: '0.8rem',
          color: '#92400e',
          display: 'flex',
          alignItems: 'center',
          gap: '8px'
        }}>
          <AlertCircle size={15} />
          <span><strong>Lifecycle Observation:</strong> {delay_stagnation_indicators}</span>
        </div>
      )}
    </div>
  );
}
