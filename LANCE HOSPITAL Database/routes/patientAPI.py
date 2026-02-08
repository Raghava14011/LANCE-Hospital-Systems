from fastapi import APIRouter, Depends, HTTPException
from auth import get_current_user, hash_password
from database import cursor , conn
from models import User,BookConsultation,DoctorDateRequest

router = APIRouter(
    prefix="/patient",
    tags=["patient"]
)

@router.get("/{username}/dashboard")
def patient_dashboard(username: str, current_user=Depends(get_current_user)):
    if current_user["role"] != "patient" or current_user["username"] != username:
        raise HTTPException(status_code=403, detail="Access denied")
    return {"msg": f"Welcome {username} (Patient)!"}


@router.get("/me")
def get_patient_details(current_user=Depends(get_current_user)):
    if current_user["role"] != "patient":
        raise HTTPException(status_code=403, detail="Access denied")

    username = current_user["username"]
    cursor.execute("""SELECT user_name, phone_no, email, role FROM "User_Data" WHERE user_name=%s""", (username,))
    patient = cursor.fetchone()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return {"patient": patient}

@router.put("/me")
def update_patient_details(updated_user: User, current_user=Depends(get_current_user)):
    if current_user["role"] != "patient":
        raise HTTPException(status_code=403, detail="Access denied")

    username = current_user["username"]

    # Check if record exists
    cursor.execute("""SELECT * FROM "User_Data" WHERE user_name=%s""", (username,))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Patient not found")

    # Hash the new password before updating
    hashed_pw = hash_password(updated_user.password)

    cursor.execute(
        """UPDATE "User_Data" 
           SET user_name=%s, phone_no=%s, email=%s, password_hash=%s
           WHERE user_name=%s
           RETURNING user_name, phone_no, email, role;""",
        (updated_user.user_name, updated_user.phone_no, updated_user.email, hashed_pw, username)
    )
    updated = cursor.fetchone()
    conn.commit()
    return {"msg": "Patient details updated successfully", "patient": updated}

@router.delete("/me")
def delete_patient_account(current_user=Depends(get_current_user)):
    if current_user["role"] != "patient":
        raise HTTPException(status_code=403, detail="Access denied")

    username = current_user["username"]

    cursor.execute("""DELETE FROM "User_Data" WHERE user_name=%s RETURNING user_name;""", (username,))
    deleted = cursor.fetchone()
    conn.commit()

    if not deleted:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    return {"msg": f"Patient account '{username}' deleted successfully"}

@router.get("/my_consultations")
def get_consultations(current_user=Depends(get_current_user)):
    if current_user["role"] != "patient":
        raise HTTPException(status_code=403, detail="Access denied")

    username = current_user["username"]
    
    cursor.execute(
        """SELECT * FROM "Consultation_Data" WHERE patient_name=%s """,
        (username,)
    )

    consultations = cursor.fetchall()

    if not consultations:
        return {"msg": "No previous consultations found", "consultations": []}

    return {"consultations": consultations}


@router.post("/book_consultation")
def book_consultation(booking: BookConsultation, current_user=Depends(get_current_user)):
    if current_user["role"] != "patient":
        raise HTTPException(status_code=403, detail="Access denied")

    patient_name = current_user["username"]

    # 1️⃣ Check if the slot is available
    cursor.execute(
        """SELECT is_available FROM "Availability"
           WHERE doctor_name=%s AND date_of_con=%s AND slot=%s""",
        (booking.doctor_name, booking.date, booking.slot)
    )
    slot_info = cursor.fetchone()

    if not slot_info:
        raise HTTPException(status_code=404, detail="Slot not found")
    if not slot_info["is_available"]:
        raise HTTPException(status_code=400, detail="Slot already booked")

    # 2️⃣ Mark slot as unavailable
    cursor.execute(
        """UPDATE "Availability"
           SET is_available = FALSE
           WHERE doctor_name=%s AND date_of_con=%s AND slot=%s""",
        (booking.doctor_name, booking.date, booking.slot)
    )

    # 3️⃣ Insert into Consultation_Data
    cursor.execute(
        """INSERT INTO "Consultation_Data" (patient_name, doctor_name, consultation_date, slot, bill)
           VALUES (%s, %s, %s, %s, %s)
           RETURNING patient_name, doctor_name, consultation_date, slot, bill""",
        (patient_name, booking.doctor_name, booking.date, booking.slot, booking.bill)
    )
    new_consultation = cursor.fetchone()
    conn.commit()

    return {
        "msg": "Consultation booked successfully",
        "consultation": new_consultation
    }

@router.post("/available_slots")
def get_available_slots(request: DoctorDateRequest, current_user=Depends(get_current_user)):
    if current_user["role"] != "patient":
        raise HTTPException(status_code=403, detail="Access denied")

    doctor_name = request.doctor_name
    date = request.date

    cursor.execute(
        """SELECT * FROM "Availability"
           WHERE doctor_name=%s AND date_of_con=%s AND is_available = TRUE
           """,
        (doctor_name, date)
    )

    slots = cursor.fetchall()
    if not slots:
        return {"msg": "No available slots", "available_slots": []}

    slot_list = [s["slot"] for s in slots]

    return {"doctor_name": doctor_name, "date": date, "available_slots": slot_list}

@router.get("/get_availab")
def list_users(current_user=Depends(get_current_user)):
    if current_user["role"] != "patient":
        raise HTTPException(status_code=403, detail="Access denied")
    cursor.execute("""SELECT doctor_name, date_of_con, slot,is_available FROM "Availability";""")
    users = cursor.fetchall()
    return {"users": users}
