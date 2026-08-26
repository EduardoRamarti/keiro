from fastapi import FastAPI, HTTPException, Path
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from uuid import UUID
import random
import string
import uuid 

app = FastAPI()

def tracking_id_generator(lenght=10):
    characters = string.ascii_letters + string.digits
    return ''.join([random.choice(characters) for _ in range(lenght)])

ALLOWED_STATUSES = ["PENDING", "IN_TRANSIT", "DELIVERED", "CANCELED"]

SHIPMENTS = [
    {
        "shipment_id": "b57cda12-ebe2-4792-84ff-0630dfa4e71e",
        "tracking_number": "TRK-9876543210",
        "status": "IN_TRANSIT",
        "seller_id": "sel_001",
        "assigned_driver_id": "drv_884",
        "vehicle_id": "veh_302",
        "origin": {
            "contact_name": "Almacén Central Tech",
            "street": "Av. Paseo de la Reforma 222",
            "city": "Ciudad de México",
            "zip_code": "06600",
            "country": "MX"
        },
        "destination": {
            "contact_name": "María González",
            "street": "Calle 60 #123",
            "city": "Mérida",
            "zip_code": "97000",
            "country": "MX"
        },
        "package_details": {
            "weight_kg": 2.5,
            "dimensions_cm": {"length": 30, "width": 20, "height": 15},
            "description": "Componentes electrónicos"
        },
        "created_at": "2026-08-21T08:30:00Z",
        "updated_at": "2026-08-22T10:15:00Z"
    },
    {
        "shipment_id": "1344c2dd-5c67-410f-a973-0240d884ba17",
        "tracking_number": "TRK-1122334455",
        "status": "PENDING",
        "seller_id": "sel_042",
        "assigned_driver_id": None,
        "vehicle_id": None,
        "origin": {
            "contact_name": "Librería El Lector",
            "street": "Av. Corrientes 1500",
            "city": "Buenos Aires",
            "zip_code": "1042",
            "country": "AR"
        },
        "destination": {
            "contact_name": "Juan Pérez",
            "street": "San Martín 450",
            "city": "Rosario",
            "zip_code": "2000",
            "country": "AR"
        },
        "package_details": {
            "weight_kg": 1.2,
            "dimensions_cm": {"length": 25, "width": 15, "height": 5},
            "description": "Libros de texto"
        },
        "created_at": "2026-08-22T17:00:00Z",
        "updated_at": "2026-08-22T17:00:00Z"
    },
    {
        "shipment_id": "3cd0c9ed-765f-47dc-a830-de814d061332",
        "tracking_number": "TRK-5566778899",
        "status": "DELIVERED",
        "seller_id": "sel_001",
        "assigned_driver_id": "drv_112",
        "vehicle_id": "veh_095",
        "origin": {
            "contact_name": "Almacén Central Tech",
            "street": "Av. Paseo de la Reforma 222",
            "city": "Ciudad de México",
            "zip_code": "06600",
            "country": "MX"
        },
        "destination": {
            "contact_name": "Carlos Slim",
            "street": "Av. Insurgentes Sur 3000",
            "city": "Ciudad de México",
            "zip_code": "04530",
            "country": "MX"
        },
        "package_details": {
            "weight_kg": 5.0,
            "dimensions_cm": {"length": 40, "width": 30, "height": 20},
            "description": "Monitor 27 pulgadas"
        },
        "created_at": "2026-08-19T09:00:00Z",
        "updated_at": "2026-08-20T14:45:00Z"
    }
]

#Nested models
class ShipmentPackageDimentionsBase(BaseModel):
    length: int
    width: int
    height: int

class ShipmentOriginBase(BaseModel):
    contact_name: str
    street: str
    city: str
    zip_code: str
    country: str

class ShipmentDestinationBase(BaseModel):
    contact_name: str
    street: str
    city: str
    zip_code: str
    country: str

class ShipmentPackageDetailsBase(BaseModel):
    weight_kg: float
    dimensions_cm: ShipmentPackageDimentionsBase
    description: str

# Base models 
class ShipmentBase(BaseModel):
    tracking_number: str
    status: str
    seller_id: str
    assigned_driver_id: str
    vehicle_id: str
    origin: ShipmentOriginBase
    destination: ShipmentDestinationBase
    package_details: ShipmentPackageDetailsBase
    created_at:  datetime
    updated_at: datetime

class ShipmentCreate(BaseModel):
    seller_id: str = Field(
        ...,
        description="Seller ID",
        examples=["sel_001"]
    )
    assigned_driver_id: Optional[str] = Field(
        description="Driver ID",
        examples=["drv_884"]
    )
    vehicle_id: Optional[str] = Field(
        description="Vehicle ID",
        examples=["veh_302"]
    )
    origin: ShipmentOriginBase = Field(
        ...,
        description="Destination info",
        examples=[{
            "contact_name": "Almacén Central Tech",
            "street": "Av. Paseo de la Reforma 222",
            "city": "Ciudad de México",
            "zip_code": "06600",
            "country": "MX"
        }]
    )
    destination: ShipmentDestinationBase = Field(
        ...,
        description="Destination info",
        examples=[{
            "contact_name": "María González",
            "street": "Calle 60 #123",
            "city": "Mérida",
            "zip_code": "97000",
            "country": "MX"
        }]
    )
    package_details: Optional[ShipmentPackageDetailsBase] = Field(
        description="Details about shipment",
        examples=[{
            "weight_kg": 2.5,
            "dimensions_cm": {"length": 30, "width": 20, "height": 15},
            "description": "Componentes electrónicos"
        }]
    )

#Response Models

class ShipmentResponse(ShipmentBase):
    shipment_id: UUID

class ShipmentCreatedResponse(ShipmentCreate):
    shipment_id: UUID
    tracking_number: str
    status: str
    created_at:  datetime 
    updated_at: datetime


@app.get("/")
def health_status():
    return {"message": "Keiro is alive"}

@app.get("/shipments/{tracking_number}/tracking", response_model=ShipmentResponse, response_description="Shipment's information found")
def ship_info(tracking_number: str = Path(
    ...,
    title="Shipment's tracking number",
    description="Full shipment's tracking number",
    example="TRK-1234567890"
)):
    for ship in SHIPMENTS:
        if ship["tracking_number"] == tracking_number:
            return ship
    raise HTTPException(status_code=404, detail="Shipment not found")

@app.post("/shipments", response_model=ShipmentResponse, response_description="Shipment created")
def post_shipment(shipment: ShipmentCreate):
    new_id = uuid.uuid4()
    tracking_number = "TRK-" + tracking_id_generator
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new_shipment = {
        "shipment_id":new_id,
        "tracking_number": tracking_number,
        "status": ALLOWED_STATUSES[0],
        "seller_id": shipment.seller_id,
        "assigned_driver_id": shipment.assigned_driver_id,
        "vehicle_id": shipment.vehicle_id,
        "origin": shipment.origin,
        "destination": shipment.destination,
        "package_details": shipment.package_details,
        "created_at":  created_at,
        "updated_at": updated_at,
        }
    SHIPMENTS.append(new_shipment)
    return new_shipment