from pydantic import BaseModel
from typing import List, Dict

class User(BaseModel):
    user_name: str
    phone_no: str
    email: str
    role: str   # "staff" | "doctor" | "patient"
    password: str

class LoginRequest(BaseModel):
    user_name: str
    password: str

class AvailabilityInput(BaseModel):
    date: str  # format: YYYY-MM-DD DOCTOR
    slot: str  # list of time slots e.g., ["09:00-10:00", "10:30-11:30"]

class BookConsultation(BaseModel):
    doctor_name: str
    date: str          # YYYY-MM-DD
    slot: str          # e.g., "09:00-10:00"
    bill: str

class DoctorDateRequest(BaseModel):
    doctor_name: str
    date: str  
