"use client";

import { useState } from "react";
import { Autocomplete } from "@react-google-maps/api";

interface DeliveryFormProps {
    onSubmit: (data: any) => void;
    onPlaceChange?: (data: any) => void;
    isWarehouseSelection?: boolean;
}

export default function DeliveryForm({ onSubmit, onPlaceChange, isWarehouseSelection = false }: DeliveryFormProps) {
    const [product, setProduct] = useState("");
    const [address, setAddress] = useState("");
    const [autocomplete, setAutocomplete] = useState<google.maps.places.Autocomplete | null>(null);

    const onLoad = (auto: google.maps.places.Autocomplete) => {
        setAutocomplete(auto);
    };

    const onPlaceChanged = () => {
        if (autocomplete !== null) {
            const place = autocomplete.getPlace();
            if (place.geometry && place.geometry.location) {
                const lat = place.geometry.location.lat();
                const lng = place.geometry.location.lng();
                const formattedAddress = place.formatted_address || "";

                setAddress(formattedAddress);

                if (onPlaceChange) {
                    onPlaceChange({
                        address: formattedAddress,
                        lat,
                        lng
                    });
                }
            }
        }
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!address || (!product && !isWarehouseSelection)) return;

        let lat = 34.0522;
        let lng = -118.2437;

        if (autocomplete) {
            const place = autocomplete.getPlace();
            if (place?.geometry?.location) {
                lat = place.geometry.location.lat();
                lng = place.geometry.location.lng();
            }
        }

        onSubmit({
            product_name: product,
            address: address,
            lat: lat,
            lng: lng
        });

        if (!isWarehouseSelection) {
            setProduct("");
            setAddress("");
        }
    };

    return (
        <form onSubmit={handleSubmit} className={isWarehouseSelection ? "" : "card"}>
            {!isWarehouseSelection && (
                <div className="input-group">
                    <label htmlFor="product">PRODUCT NAME</label>
                    <input
                        id="product"
                        type="text"
                        placeholder="e.g., Medical Supplies"
                        value={product}
                        onChange={(e) => setProduct(e.target.value)}
                        required
                    />
                </div>
            )}

            <div className="input-group">
                <label htmlFor="address">
                    {isWarehouseSelection ? "WAREHOUSE ADDRESS" : "DESTINATION ADDRESS"}
                </label>
                <Autocomplete onLoad={onLoad} onPlaceChanged={onPlaceChanged}>
                    <input
                        id="address"
                        type="text"
                        placeholder={isWarehouseSelection ? "Enter warehouse location" : "Enter destination"}
                        value={address}
                        onChange={(e) => setAddress(e.target.value)}
                        required
                    />
                </Autocomplete>
            </div>

            <button type="submit" style={{ marginTop: '0.5rem' }}>
                {isWarehouseSelection ? "SET WAREHOUSE" : "GENERATE LOGISTICS PLAN"}
            </button>

            {!isWarehouseSelection && (
                <p style={{ fontSize: '0.7rem', color: '#64748b', marginTop: '1rem', textAlign: 'center' }}>
                    Decision logic will be processed by Ω-AI engine.
                </p>
            )}
        </form>
    );
}
