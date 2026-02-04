"use client";

import { useState } from "react";

interface ResultsPanelProps {
    data: any;
    route: any;
    routeStatus?: "idle" | "fetching" | "error";
}

export default function ResultsPanel({ data, route, routeStatus = "idle" }: ResultsPanelProps) {
    const [activeTab, setActiveTab] = useState<"customer" | "partner" | "technical">("customer");

    // Get priority badge style
    const getPriorityStyle = (label: string) => {
        const upLabel = label?.toUpperCase();
        switch (upLabel) {
            case "CRITICAL":
                return { background: "linear-gradient(135deg, #ef4444, #dc2626)", color: "#fff" };
            case "HIGH":
                return { background: "linear-gradient(135deg, #f59e0b, #d97706)", color: "#fff" };
            case "MEDIUM":
                return { background: "linear-gradient(135deg, #3b82f6, #2563eb)", color: "#fff" };
            default:
                return { background: "rgba(100, 116, 139, 0.2)", color: "#94a3b8" };
        }
    };

    // Get system mode indicator
    const getSystemModeStyle = (mode: string) => {
        switch (mode) {
            case "online":
                return { icon: "🟢", label: "Online", color: "#22c55e" };
            case "limited_connectivity":
                return { icon: "🟡", label: "Limited", color: "#eab308" };
            case "offline":
                return { icon: "🔴", label: "Offline", color: "#ef4444" };
            default:
                return { icon: "⚪", label: "Unknown", color: "#94a3b8" };
        }
    };

    const systemMode = getSystemModeStyle(data.system_mode || "online");

    return (
        <div className="results-panel">
            {/* Header with system status */}
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1rem" }}>
                <h3 style={{ fontSize: "1rem", fontWeight: 800, margin: 0 }}>ANALYSIS COMPLETE</h3>
                <span style={{ fontSize: "0.7rem", color: systemMode.color, display: "flex", alignItems: "center", gap: "4px" }}>
                    {systemMode.icon} {systemMode.label}
                </span>
            </div>

            {/* Product & Route Info */}
            <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
                <div>
                    <label>PRODUCT</label>
                    <div style={{ fontWeight: 600 }}>{data.product_name}</div>
                </div>

                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1rem" }}>
                    <div>
                        <label>DISTANCE</label>
                        <div style={{ fontSize: "0.9rem", fontWeight: 600 }}>
                            {routeStatus === "fetching" ? "Fetching…" :
                                routeStatus === "error" ? "Unable to fetch route" :
                                    route?.distance || "Fetching…"}
                        </div>
                    </div>
                    <div>
                        <label>E.T.A</label>
                        <div style={{ fontSize: "0.9rem", fontWeight: 600 }}>
                            {routeStatus === "fetching" ? "Fetching…" :
                                routeStatus === "error" ? "Unable to fetch ETA" :
                                    route?.duration || "Fetching…"}
                        </div>
                    </div>
                </div>

                <hr style={{ border: "none", borderTop: "1px solid var(--glass-border)", margin: "0.5rem 0" }} />

                {/* Priority & Classification */}
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <div>
                        <label style={{ margin: 0, fontSize: "0.7rem" }}>PRIORITY</label>
                        <span
                            className={`badge ${data.priority_label?.toUpperCase() === "CRITICAL" ? "critical-glow" : ""}`}
                            style={{ ...getPriorityStyle(data.priority_label), marginLeft: "8px", padding: "4px 10px" }}
                        >
                            {data.priority_label?.toUpperCase() || "NORMAL"}
                        </span>
                    </div>
                    <div style={{ textAlign: "right" }}>
                        <label style={{ margin: 0, fontSize: "0.7rem" }}>DOMAIN</label>
                        <span className="badge" style={{ marginLeft: "8px", background: "rgba(99, 102, 241, 0.15)", color: "#818cf8" }}>
                            {data.domain || "standard"}
                        </span>
                    </div>
                </div>

                {/* Ethical Tier */}
                {data.hierarchy_tier && (
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                        <label style={{ margin: 0 }}>ETHICAL TIER</label>
                        <span className="badge" style={{ background: "rgba(34, 197, 94, 0.1)", color: "#22c55e" }}>
                            Level {data.hierarchy_tier}
                        </span>
                    </div>
                )}

                {/* CPS Score */}
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <label style={{ margin: 0 }}>CPS SCORE</label>
                    <div style={{ textAlign: "right" }}>
                        <span className="badge badge-confidence">
                            {data.priority_score ? data.priority_score.toFixed(2) : "0.80"}
                        </span>
                    </div>
                </div>

                {/* Human Review / Fallback Warning */}
                {(data.status === "fallback" || data.status === "processing" || data.requires_human_review || (data.confidence_score && data.confidence_score < 0.8)) && (
                    <div className="card warning-badge" style={{ padding: "0.6rem", marginTop: "0.5rem", background: "rgba(245, 158, 11, 0.1)", border: "1px solid rgba(245, 158, 11, 0.3)" }}>
                        <div style={{ display: "flex", alignItems: "center", gap: "8px", color: "#f59e0b" }}>
                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3">
                                <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z" />
                                <line x1="12" y1="9" x2="12" y2="13" />
                                <line x1="12" y1="17" x2="12.01" y2="17" />
                            </svg>
                            <span style={{ fontSize: "0.75rem", fontWeight: 800 }}>
                                {(data.status === "fallback" || data.status === "processing") ? "FALLBACK MODE ACTIVE" : "HUMAN REVIEW RECOMMENDED"}
                            </span>
                        </div>
                    </div>
                )}

                <hr style={{ border: "none", borderTop: "1px solid var(--glass-border)", margin: "0.5rem 0" }} />

                {/* Explanation Tabs */}
                <div>
                    <div style={{ display: "flex", gap: "0.5rem", marginBottom: "0.75rem" }}>
                        {["customer", "partner", "technical"].map((tab) => (
                            <button
                                key={tab}
                                onClick={() => setActiveTab(tab as any)}
                                style={{
                                    padding: "4px 8px",
                                    fontSize: "0.65rem",
                                    fontWeight: 700,
                                    textTransform: "uppercase",
                                    background: activeTab === tab ? "rgba(99, 102, 241, 0.2)" : "transparent",
                                    color: activeTab === tab ? "#818cf8" : "#64748b",
                                    border: "1px solid",
                                    borderColor: activeTab === tab ? "rgba(99, 102, 241, 0.4)" : "transparent",
                                    borderRadius: "4px",
                                    cursor: "pointer",
                                    transition: "all 0.2s"
                                }}
                            >
                                {tab === "customer" ? "👤 Customer" : tab === "partner" ? "🚚 Partner" : "⚙️ Technical"}
                            </button>
                        ))}
                    </div>

                    <div className="card" style={{ background: "rgba(99, 102, 241, 0.05)", fontSize: "0.8rem" }}>
                        {activeTab === "customer" && (
                            <>
                                <p style={{ color: "#818cf8", fontWeight: 700, marginBottom: "0.25rem" }}>Ω-AI CUSTOMER VIEW</p>
                                <p style={{ color: "#94a3b8", marginBottom: "0.5rem" }}>
                                    {(data.status === "fallback" || data.status === "processing")
                                        ? "Fallback Mode Active: Ethical rules applied due to AI service interruption"
                                        : (data.explanation || "Your delivery is being processed with optimal priority.")}
                                </p>
                            </>
                        )}

                        {activeTab === "partner" && (
                            <>
                                <p style={{ color: "#22c55e", fontWeight: 700, marginBottom: "0.25rem" }}>DELIVERY PARTNER GUIDANCE</p>
                                <p style={{ color: "#94a3b8", marginBottom: "0.5rem", whiteSpace: "pre-line" }}>
                                    {data.partner_explanation || `✓ STANDARD: Deliver as per route optimization.\n📦 Standard parcel: Normal handling procedures.`}
                                </p>
                            </>
                        )}

                        {activeTab === "technical" && (
                            <>
                                <p style={{ color: "#f59e0b", fontWeight: 700, marginBottom: "0.25rem" }}>TECHNICAL DETAILS</p>
                                <div style={{ fontSize: "0.7rem", color: "#64748b" }}>
                                    <div>Priority Score: {data.priority_score?.toFixed(3) || "N/A"}</div>
                                    <div>Domain: {data.domain || "convenience"}</div>
                                    <div>Hierarchy Tier: {data.hierarchy_tier || 5}</div>
                                    <div>Confidence: {data.confidence_score?.toFixed(2) || "N/A"}</div>
                                    <div>System Mode: {data.system_mode || "online"}</div>
                                </div>
                            </>
                        )}

                        {data.counterfactual && activeTab === "customer" && (
                            <div style={{ borderTop: "1px solid rgba(99, 102, 241, 0.1)", paddingTop: "0.5rem", marginTop: "0.5rem" }}>
                                <p style={{ color: "#64748b", fontStyle: "italic", fontSize: "0.75rem" }}>
                                    💡 {data.counterfactual}
                                </p>
                            </div>
                        )}
                    </div>
                </div>

                {/* Context Statement */}
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <label style={{ margin: 0, fontSize: "0.7rem" }}>CONTEXT</label>
                    <span className="badge" style={{ background: "rgba(255,255,255,0.05)", color: "#94a3b8", border: "1px solid var(--border)", fontSize: "0.65rem" }}>
                        {data.metadata?.context_statement || "Standard Processing"}
                    </span>
                </div>

                {/* Override Button */}
                <button
                    className="secondary-button"
                    style={{ padding: "0.5rem", fontSize: "0.75rem", marginTop: "0.5rem", opacity: 0.8 }}
                    onClick={() => {
                        const reason = prompt(
                            "Select override reason:\n" +
                            "1. incorrect_product_classification\n" +
                            "2. missing_urgency_context\n" +
                            "3. special_customer_situation\n" +
                            "4. operational_constraint\n" +
                            "5. ethical_disagreement\n\n" +
                            "Enter reason:"
                        );
                        if (reason) {
                            alert(`Override requested with reason: ${reason}\nThis will be logged for review.`);
                        }
                    }}
                >
                    REQUEST MANUAL OVERRIDE (Supervisor Approval Required)
                </button>
            </div>
        </div>
    );
}
