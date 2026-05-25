from passlib.context import CryptContext
from fastapi import APIRouter,Depends,HTTPException
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from app.schemas.user_schema import UserCreate,UserLogin
from app.db.database import get_db
from app.models.user import User
from jose import jwt,JWTError
from datetime import datetime, timedelta


SECRET_KEY = "mysecretkey"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

security = HTTPBearer()




router = APIRouter()


pwd_context = CryptContext(schemes=["bcrypt"],deprecated = "auto")

def hashpassword(password):
    return pwd_context.hash(password)

def create_access_token(data:dict):

    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes= ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp":expire})

    encoded_jwt = jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)

    return encoded_jwt

def verify_password(password,hashpassword):
    return pwd_context.verify(password,hashpassword)

def get_current_user(credentials = Depends(security),db:Session = Depends(get_db)):
    credentials_exception = HTTPException(status_code=401,detail="Invalid Credentials")

    token = credentials.credentials
    try:
        
        payload = jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])

        username = payload.get("sub")

        if not username:
            raise credentials_exception
        
    except JWTError:
        raise credentials_exception
    
    user = db.query(User).filter(User.username == username).first()

    if user is None:
        raise credentials_exception

    return user



@router.post("/signup")
def signup(user:UserCreate,db:Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.username == user.username).first()

    if existing_user:
        raise HTTPException(status_code=400,detail="user already exists")
    
    new_user = User(username = user.username,
                    hashed_password = hashpassword(user.password))
    
    db.add(new_user)
    db.commit()

    return {"message": "user created"}

@router.post("/login")
def login(user:UserLogin,db:Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()

    if not db_user:
        raise HTTPException(status_code=401,detail="invalid credentials")

    if not verify_password(user.password,db_user.hashed_password):
        raise HTTPException(status_code=401,detail="invalid credentials")
    
    access_token = create_access_token({"sub":db_user.username})

    return {"access_token":access_token,"token_type":"bearer"}
