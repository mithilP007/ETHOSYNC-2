"use client";

import { useState, useEffect } from "react";
import { LoadScript } from "@react-google-maps/api";
import MapComponent from "@/components/Map";
import DeliveryForm from "@/components/DeliveryForm";
import ResultsPanel from "@/components/ResultsPanel";
import MetricsPanel from "@/components/MetricsPanel";

const GOOGLE_MAPS_API_KEY = process.env.NEXT_PUBLIC_GOOGLE_MAPS_API_KEY || "";

export default function Dashboard() {
  const [deliveryData, setDeliveryData] = useState<any>(null);
  const [routeInfo, setRouteInfo] = useState<any>(null);
  const [activeWarehouse, setActiveWarehouse] = useState<{
    lat: number;
    lng: number;
    address: string;
    source: "gps" | "manual";
  } | null>(null);
  const [tentativeDestination, setTentativeDestination] = useState<any>(null);
  const [routeStatus, setRouteStatus] = useState<"idle" | "fetching" | "error">("idle");
  const [geoStatus, setGeoStatus] = useState<"detecting" | "denied" | "granted" | "idle">("detecting");

  // Phase 5: Automatic Warehouse Detection with Real-Time Tracking
  useEffect(() => {
    if (typeof window === "undefined") return;

    if (!navigator.geolocation) {
      setGeoStatus("denied");
      return;
    }

    setGeoStatus("detecting");

    const watchId = navigator.geolocation.watchPosition(
      async (position) => {
        const { latitude, longitude } = position.coords;
        try {
          const response = await fetch(`http://127.0.0.1:8000/api/v1/reverse-geocode?lat=${latitude}&lng=${longitude}`);
          const data = await response.json();

          setActiveWarehouse((prev) => {
            if (prev?.source === "manual") return prev;
            return {
              lat: latitude,
              lng: longitude,
              address: data.address || `Detected: ${latitude.toFixed(4)}, ${longitude.toFixed(4)}`,
              source: "gps"
            };
          });
          setGeoStatus("granted");
        } catch (error) {
          console.error("Reverse Geocode Error:", error);
          setGeoStatus("denied");
        }
      },
      (error) => {
        console.warn("Location access denied or failed:", error.message);
        setGeoStatus("denied");
      },
      { timeout: 8000, enableHighAccuracy: true, maximumAge: 10000 }
    );

    return () => navigator.geolocation.clearWatch(watchId);
  }, []);

  // Real-Time Routing Engine Effect
  useEffect(() => {
    const fetchRealTimeRoute = async () => {
      if (!activeWarehouse || !tentativeDestination) return;

      // Ensure we have valid non-zero coordinates to avoid 0.0km bug
      if (activeWarehouse.lat === 0 || activeWarehouse.lng === 0 ||
        tentativeDestination.lat === 0 || tentativeDestination.lng === 0) {
        return;
      }

      setRouteStatus("fetching");
      setRouteInfo(null); // Invalidate previous

      try {
        const originStr = `${activeWarehouse.lat},${activeWarehouse.lng}`;
        const destinationStr = `${tentativeDestination.lat},${tentativeDestination.lng}`;

        const response = await fetch(
          `http://127.0.0.1:8000/api/v1/get-route?origin=${encodeURIComponent(originStr)}&destination=${encodeURIComponent(destinationStr)}`
        );
        const routeResult = await response.json();

        if (routeResult.error) {
          setRouteStatus("error");
        } else {
          setRouteInfo({
            distance: `${routeResult.distance_km.toFixed(1)} km`,
            duration: `${routeResult.duration_mins.toFixed(0)} mins`,
            polyline: routeResult.polyline
          });
          setRouteStatus("idle");
        }
      } catch (error) {
        console.error("Live Route Fetch Error:", error);
        setRouteStatus("error");
      }
    };

    fetchRealTimeRoute();
  }, [tentativeDestination, activeWarehouse]);

  const handleDeliverySubmit = async (data: any) => {
    // Phase 10: Instant Deterministic Classification (No Latency)
    const name = data.product_name.toLowerCase();
    let priority = "NORMAL";
    let domain = "convenience";
    let tier = 5;
    let contextMsg = "Standard Processing (Initial)";

    if (name.includes("insulin") || name.includes("vaccine") || name.includes("blood")) {
      priority = "CRITICAL";
      domain = "medical";
      tier = 1;
      contextMsg = "Life-critical medical delivery";
    } else if (name.includes("food") || name.includes("milk") || name.includes("cake")) {
      priority = "HIGH";
      domain = "perishable";
      tier = 2;
      contextMsg = "Time-sensitive perishable goods";
    }

    // Set optimistic state immediately
    setDeliveryData({
      product_name: data.product_name,
      status: "processing",
      priority_label: priority,
      domain: domain,
      hierarchy_tier: tier,
      destination_lat: data.lat,
      destination_lng: data.lng,
      destination_address: data.address,
      confidence_score: 0.8, // Instant confidence
      explanation: "Deterministic ethical rules applied instantly. Synchronizing with AI engine...",
      metadata: {
        context_statement: contextMsg,
        is_instant: true
      }
    });

    try {
      const response = await fetch("http://127.0.0.1:8000/api/v1/submit-delivery-request", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          product_name: data.product_name,
          destination_address: data.address
        })
      });
      const result = await response.json();
      setDeliveryData(result);
    } catch (error) {
      console.error("API Error:", error);

      // Phase 9: Deterministic Fallback Logic
      const name = data.product_name.toLowerCase();
      let priority = "NORMAL";
      let domain = "convenience";
      let tier = 5;
      let contextMsg = "Standard Processing (Fallback)";

      if (name.includes("insulin") || name.includes("vaccine") || name.includes("blood")) {
        priority = "CRITICAL";
        domain = "medical";
        tier = 1;
        contextMsg = "Life-critical medical delivery (Fallback)";
      } else if (name.includes("food") || name.includes("milk")) {
        priority = "HIGH";
        domain = "perishable";
        tier = 2;
        contextMsg = "Perishable goods (Fallback)";
      }

      setDeliveryData({
        product_name: data.product_name,
        status: "fallback",
        priority_label: priority,
        domain: domain,
        hierarchy_tier: tier,
        confidence_score: 0.8, // Reduced but not zero
        explanation: "Fallback Mode Active: Ethical rules applied due to AI service interruption.",
        metadata: {
          context_statement: contextMsg,
          is_fallback: true
        }
      });
      setRouteInfo(null);
      setRouteStatus("idle");
    }
  };

  return (
    <LoadScript googleMapsApiKey={GOOGLE_MAPS_API_KEY} libraries={["places"]}>
      <aside className="sidebar">
        <section>
          <h2 style={{ fontSize: '1.2rem', marginBottom: '1rem', fontWeight: 700 }}>New Delivery</h2>
          <DeliveryForm
            onSubmit={handleDeliverySubmit}
            onPlaceChange={setTentativeDestination}
          />
        </section>

        <section className="card" style={{ marginTop: 'auto' }}>
          <h3 style={{ fontSize: '0.9rem', marginBottom: '0.5rem', opacity: 0.7 }}>Warehouse (Home)</h3>
          <p style={{ fontSize: '0.85rem', fontWeight: 600, color: geoStatus === "denied" ? "#ef4444" : "inherit" }}>
            {geoStatus === "detecting" ? "🛰️ Detecting location..." :
              geoStatus === "denied" ? "❌ Location access denied" :
                activeWarehouse ? activeWarehouse.address : "Set location below"}
          </p>
          {geoStatus === "denied" && (
            <button
              onClick={() => setGeoStatus("idle")}
              style={{ fontSize: "0.6rem", background: "none", border: "none", color: "#818cf8", textDecoration: "underline", cursor: "pointer", padding: 0 }}
            >
              Enter address manually
            </button>
          )}
        </section>

        <MetricsPanel />
      </aside>

      <main>
        {(!activeWarehouse && geoStatus !== "detecting") && (
          <div className="card" style={{
            position: 'absolute',
            top: '50%',
            left: '50%',
            transform: 'translate(-50%, -50%)',
            zIndex: 1000,
            maxWidth: '400px',
            textAlign: 'center',
            boxShadow: '0 0 40px rgba(0,0,0,0.5)',
            border: '1px solid var(--glass-border)'
          }}>
            <h2 style={{ marginBottom: '1rem', background: 'linear-gradient(to right, #818cf8, #c084fc)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
              SET WAREHOUSE LOCATION
            </h2>
            <p style={{ fontSize: '0.85rem', color: '#94a3b8', marginBottom: '1.5rem' }}>
              {geoStatus === "denied"
                ? "Location access was denied. Please enter your warehouse address manually to start deliveries."
                : "Please enter your warehouse address to begin optimization."}
            </p>
            <DeliveryForm
              isWarehouseSelection
              onSubmit={(data: any) => {
                setActiveWarehouse({ ...data, source: 'manual' });
                setGeoStatus("idle");
                setTentativeDestination(null);
                setRouteInfo(null);
              }}
              onPlaceChange={setTentativeDestination}
            />
          </div>
        )}
        <MapComponent
          destination={deliveryData}
          warehouse={activeWarehouse}
          routes={routeInfo?.polyline ? [{ points: routeInfo.polyline }] : []}
        />
        {deliveryData && (
          <ResultsPanel
            data={deliveryData}
            route={routeInfo}
            routeStatus={routeStatus}
          />
        )}
      </main>
    </LoadScript>
  );
}
