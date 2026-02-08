from fastapi import APIRouter, Depends, HTTPException
from database import cursor, conn
from models import User
from auth import get_current_user, hash_password

router = APIRouter(
    prefix="/staff",
    tags=["staff"]
)

@router.get("/all_user_list")
def list_users(current_user=Depends(get_current_user)):
    if current_user["role"] != "staff":
        raise HTTPException(status_code=403, detail="Access denied")
    cursor.execute("""SELECT user_name, email, role FROM "User_Data";""")
    users = cursor.fetchall()
    return {"users": users}

@router.get("/get_avail")
def list_users(current_user=Depends(get_current_user)):
    if current_user["role"] != "staff":
        raise HTTPException(status_code=403, detail="Access denied")
    cursor.execute("""SELECT doctor_name, date_of_con, slot,is_available FROM "Availability";""")
    users = cursor.fetchall()
    return {"users": users}

@router.get("/get_consult")
def list_users(current_user=Depends(get_current_user)):
    if current_user["role"] != "staff":
        raise HTTPException(status_code=403, detail="Access denied")
    cursor.execute("""SELECT patient_name ,doctor_name,consultation_date FROM "Consultation_Data";""")
    users = cursor.fetchall()
    return {"users": users}


@router.put("/users/{username}")
def update_user(username: str, updated_user: User, current_user=Depends(get_current_user)):
    if current_user["role"] != "staff":
        raise HTTPException(status_code=403, detail="Access denied")

    cursor.execute("""SELECT * FROM "User_Data" WHERE user_name=%s""", (username,))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="User not found")

    hashed_pw = hash_password(updated_user.password)
    cursor.execute(
        """UPDATE "User_Data" SET user_name=%s, phone_no=%s, email=%s, role=%s, password_hash=%s 
           WHERE user_name=%s RETURNING *;""",
        (updated_user.user_name, updated_user.phone_no, updated_user.email, updated_user.role, hashed_pw, username)
    )
    conn.commit()
    return {"msg": "User updated successfully"}

@router.delete("/user/{username}")
def delete_user(username: str, current_user=Depends(get_current_user)):
    if current_user["role"] != "staff":
        raise HTTPException(status_code=403, detail="Access denied")
    cursor.execute("""DELETE FROM "User_Data" WHERE user_name=%s RETURNING *;""", (username,))
    deleted = cursor.fetchone()
    conn.commit()
    if not deleted:
        raise HTTPException(status_code=404, detail="User not found")
    return {"msg": f"User {username} deleted successfully"}

@router.get("/user/{username}")
def get_single_user(username: str, current_user=Depends(get_current_user)):
    if current_user["role"] != "staff":
        raise HTTPException(status_code=403, detail="Access denied")
    
    cursor.execute("""SELECT user_name, phone_no, email, role FROM "User_Data" WHERE user_name=%s;""", (username,))
    user = cursor.fetchone()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "user_name": user[0],
        "phone_no": user[1],
        "email": user[2],
        "role": user[3]
    }

