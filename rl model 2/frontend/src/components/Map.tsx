"use client";

import { useMemo } from "react";
import { GoogleMap, Marker, Polyline } from "@react-google-maps/api";

interface MapProps {
    destination?: {
        destination_lat: number;
        destination_lng: number;
        destination_address: string;
        priority_label?: string;
    };
    warehouse?: {
        lat: number;
        lng: number;
        address: string;
    } | null;
    routes?: { points: string }[];
}

const mapContainerStyle = {
    width: "100%",
    height: "100%",
};

const defaultCenter = {
    lat: 20,
    lng: 0,
};

const mapOptions: google.maps.MapOptions = {
    disableDefaultUI: true,
    zoomControl: true,
    styles: [
        { elementType: "geometry", stylers: [{ color: "#242f3e" }] },
        { elementType: "labels.text.stroke", stylers: [{ color: "#242f3e" }] },
        { elementType: "labels.text.fill", stylers: [{ color: "#746855" }] },
        {
            featureType: "administrative.locality",
            elementType: "labels.text.fill",
            stylers: [{ color: "#d59563" }],
        },
        {
            featureType: "poi",
            elementType: "labels.text.fill",
            stylers: [{ color: "#d59563" }],
        },
        {
            featureType: "road",
            elementType: "geometry",
            stylers: [{ color: "#38414e" }],
        },
        {
            featureType: "water",
            elementType: "geometry",
            stylers: [{ color: "#17263c" }],
        },
    ],
    minZoom: 2,
};

export default function MapComponent({ destination, warehouse, routes = [] }: MapProps) {
    const center = useMemo(() => {
        if (warehouse) return { lat: warehouse.lat, lng: warehouse.lng };
        return defaultCenter;
    }, [warehouse]);

    return (
        <div className="map-container" style={{ height: "100%", width: "100%", position: "relative" }}>
            <GoogleMap
                mapContainerStyle={mapContainerStyle}
                center={center}
                zoom={warehouse ? 12 : 2}
                options={mapOptions}
            >
                {warehouse && !isNaN(warehouse.lat) && !isNaN(warehouse.lng) && (
                    <Marker
                        position={{ lat: warehouse.lat, lng: warehouse.lng }}
                        label="🏭"
                        title={`Warehouse: ${warehouse.address}`}
                    />
                )}

                {destination && !isNaN(destination.destination_lat) && !isNaN(destination.destination_lng) && (
                    <Marker
                        position={{ lat: destination.destination_lat, lng: destination.destination_lng }}
                        label="📦"
                        title={`Destination: ${destination.destination_address}`}
                    />
                )}


                {routes.map((route, index) => {
                    const geometry = window.google?.maps?.geometry;
                    if (!geometry || !geometry.encoding || !route.points) return null;

                    return (
                        <Polyline
                            key={index}
                            path={geometry.encoding.decodePath(route.points)}
                            options={{
                                strokeColor: "#6366f1",
                                strokeOpacity: 0.8,
                                strokeWeight: 4,
                            }}
                        />
                    );
                })}

            </GoogleMap>

            <div style={{
                position: "absolute",
                bottom: "2rem",
                left: "2rem",
                zIndex: 10,
                pointerEvents: "none"
            }}>
                <div className="badge" style={{ background: "rgba(99, 102, 241, 0.2)", color: "#818cf8", backdropFilter: "blur(8px)", border: "1px solid rgba(99, 102, 241, 0.4)" }}>
                    {warehouse ? `ACTIVE WAREHOUSE: ${warehouse.address.slice(0, 30)}...` : "WAITING FOR WAREHOUSE DETECTION..."}
                </div>
            </div>
        </div>
    );
}
