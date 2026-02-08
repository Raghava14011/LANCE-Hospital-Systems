from fastapi import APIRouter, Depends, HTTPException
from auth import get_current_user, hash_password
from models import AvailabilityInput
from database import cursor,conn

router = APIRouter(
    prefix="/doctor",
    tags=["doctor"]
)

@router.post("/availability")
def set_availability(availability: AvailabilityInput, current_user=Depends(get_current_user)):
    if current_user["role"] != "doctor":
        raise HTTPException(status_code=403, detail="Access denied")

    doctor_name = current_user["username"]

    # Store the availability as JSON in the table
    # Assuming table "Availability" has columns: doctor_name (text), date (date), slots (jsonb)
    cursor.execute(
    """INSERT INTO "Availability" (doctor_name, date_of_con, slot, is_available)
       VALUES (%s, %s, %s, %s)
       RETURNING doctor_name, date_of_con, slot, is_available;""",
    (doctor_name, availability.date, availability.slot, True)  # <-- provide a value
)

    inserted = cursor.fetchone()
    conn.commit()
    return {"msg": "Availability added successfully", "availability": inserted}
