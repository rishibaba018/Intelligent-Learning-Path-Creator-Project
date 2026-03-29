from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
import joblib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Database Configuration (stable path: always uses backend/users.db)
DATABASE_URL = f"sqlite:///{(BASE_DIR / 'users.db').as_posix()}"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password = Column(String)  # For demo only; store hashed passwords in production.


Base.metadata.create_all(bind=engine)

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# Load AI Brain (stable path: always uses backend/brain.pkl)
model = None
try:
    model = joblib.load(str(BASE_DIR / "brain.pkl"))
except Exception:
    # Model will remain None; /predict will guard against this.
    print("Warning: brain.pkl not found. Please run train.py first.")


class UserAuth(BaseModel):
    username: str
    password: str


class QuizResult(BaseModel):
    score: int
    time_taken: int


# --- AUTH ENDPOINTS ---
@app.post("/signup")
async def signup(user: UserAuth):
    db = SessionLocal()
    try:
        db_user = db.query(User).filter(User.username == user.username).first()
        if db_user:
            raise HTTPException(status_code=400, detail="Username already exists")

        new_user = User(username=user.username, password=user.password)
        db.add(new_user)
        db.commit()
        return {"message": "Success"}
    finally:
        db.close()


@app.post("/login")
async def login(user: UserAuth):
    db = SessionLocal()
    try:
        db_user = (
            db.query(User)
            .filter(User.username == user.username, User.password == user.password)
            .first()
        )
        if not db_user:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        return {"message": "Login successful"}
    finally:
        db.close()


# --- AI PREDICTOR ---
@app.post("/predict")
async def predict_path(data: QuizResult):
    if model is None:
        raise HTTPException(
            status_code=500,
            detail="Model not loaded. Please run train.py to generate brain.pkl.",
        )

    prediction = model.predict([[data.score, data.time_taken]])
    _level = int(prediction[0])  # The current roadmap is derived from score/time bands.

    roadmap = {"title": "", "desc": "Tailored to your speed and accuracy.", "steps": []}

    if data.score == 100:
        roadmap["title"] = "Mastery Achievement"
        roadmap["steps"] = ["Expert Architecture", "System Scaling"]
        roadmap["steps"].append(
            "Fast-Track: Production Deployment"
            if data.time_taken < 15
            else "Deep Dive: Performance Optimization"
        )
    elif data.score >= 75:
        roadmap["title"] = "Advanced Practitioner"
        roadmap["steps"] = ["Complex State Management", "API Security", "Review: Missed Edge Cases"]
    elif data.score >= 50:
        roadmap["title"] = "Intermediate Learner"
        roadmap["steps"] = ["Functional Logic", "Data Structures", "Practice Project"]
    else:
        roadmap["title"] = "Foundation Builder"
        roadmap["steps"] = ["Syntax Basics", "Variable Scoping", "Basic Debugging"]

    return roadmap