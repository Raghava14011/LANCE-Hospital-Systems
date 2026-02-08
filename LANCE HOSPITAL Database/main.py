from fastapi import FastAPI
from routes import staffAPI, doctorAPI, patientAPI
from routes import userAPI   
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 👈 "*" allows all origins, you can restrict later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(staffAPI.router)
app.include_router(doctorAPI.router)
app.include_router(patientAPI.router)
app.include_router(userAPI.router)  
