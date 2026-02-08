from fastapi import APIRouter, HTTPException
from database import cursor, conn
from models import User, LoginRequest
from auth import hash_password, verify_password, create_access_token
from datetime import timedelta

router = APIRouter(
    tags=["user"]
)

# -----------------------------
# Create a new user (staff/doctor/patient)
# -----------------------------
@router.post("/create_user")
def create_user(new_user: User):
    # Check if user already exists
    cursor.execute("""SELECT * FROM "User_Data" WHERE user_name=%s""", (new_user.user_name,))
    if cursor.fetchone():
        raise HTTPException(status_code=400, detail="User already exists")

    # Hash the password
    hashed_pw = hash_password(new_user.password)

    # Insert into database
    cursor.execute(
        """INSERT INTO "User_Data" (user_name, phone_no, email, role, password_hash)
           VALUES (%s, %s, %s, %s, %s) RETURNING user_name, phone_no, email, role;""",
        (new_user.user_name, new_user.phone_no, new_user.email, new_user.role, hashed_pw)
    )
    created_user = cursor.fetchone()
    conn.commit()

    return {"msg": "User created successfully", "user": created_user}


# -----------------------------
# Login endpoint (for staff, doctor, patient)
# -----------------------------
@router.post("/login")
def login(request: LoginRequest):
    # Fetch user by username
    cursor.execute("""SELECT * FROM "User_Data" WHERE user_name=%s""", (request.user_name,))
    user = cursor.fetchone()

    if not user or not verify_password(request.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    # Create JWT token
    access_token = create_access_token(
        data={"sub": user["user_name"], "role": user["role"]},
        expires_delta=timedelta(minutes=60)
    )

    # Role-based redirect URL
    redirect_url = f"/{user['user_name']}/{user['role']}/dashboard"

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user["role"],
        "redirect_url": redirect_url
    }
