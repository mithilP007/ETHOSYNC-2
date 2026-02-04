"use client";

import { useEffect, useState } from "react";

export default function MetricsPanel() {
    const [metrics, setMetrics] = useState<any>(null);

    useEffect(() => {
        const fetchMetrics = () => {
            fetch("http://127.0.0.1:8000/api/v1/performance-metrics")
                .then(res => res.json())
                .then(data => setMetrics(data))
                .catch(err => console.error("Metrics fetch error:", err));
        };

        fetchMetrics();
        const interval = setInterval(fetchMetrics, 5000);
        return () => clearInterval(interval);
    }, []);

    if (!metrics) return null;

    return (
        <div className="card" style={{ marginTop: '1.5rem', background: 'rgba(0,0,0,0.2)' }}>
            <h4 style={{ fontSize: '0.75rem', fontWeight: 800, color: '#64748b', marginBottom: '1rem', letterSpacing: '1px' }}>
                SYSTEM PERFORMANCE SNAPSNOT
            </h4>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                <div style={{ borderLeft: '2px solid var(--accent)', paddingLeft: '0.75rem' }}>
                    <div style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--accent)' }}>
                        {(metrics.ethical_compliance_score * 100).toFixed(0)}%
                    </div>
                    <label style={{ margin: 0, fontSize: '0.65rem' }}>ETHICAL COMPLIANCE</label>
                </div>

                <div style={{ borderLeft: '2px solid var(--primary)', paddingLeft: '0.75rem' }}>
                    <div style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--primary)' }}>
                        {metrics.average_delay_reduction_pct}%
                    </div>
                    <label style={{ margin: 0, fontSize: '0.65rem' }}>AVERAGE DELAY ↓</label>
                </div>
            </div>

            <div style={{ marginTop: '1rem', background: 'rgba(255,255,255,0.02)', padding: '0.5rem', borderRadius: '4px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.25rem' }}>
                    <span style={{ fontSize: '0.7rem' }}>Harm Reduction Index</span>
                    <span style={{ fontSize: '0.7rem', fontWeight: 800 }}>{metrics.harm_reduction_index}/10</span>
                </div>
                <div style={{ width: '100%', height: '4px', background: 'rgba(255,255,255,0.1)', borderRadius: '2px' }}>
                    <div style={{ width: `${metrics.harm_reduction_index * 10}%`, height: '100%', background: 'var(--accent)', borderRadius: '2px' }}></div>
                </div>
            </div>
        </div>
    );
}
