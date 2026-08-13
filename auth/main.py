from fastapi import FastAPI, HTTPException, Depends, status
from sqlalchemy.orm import Session
import models, schemas, utils
from auth_database import get_db
from auth_config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES
from jose import jwt, JWTError
from datetime import datetime, timedelta
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm


# Helper function that takes user data and creates a JWT token
def create_access_token(data: dict):
    to_encode = data.copy()
    # Set the expiration time for the token
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    # Encode the token using the secret key and algorithm
    encode_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encode_jwt

app = FastAPI()

@app.post("/signup")
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # Check if the username or email already exists in the database
    existing_user = db.query(models.User).filter(
        (models.User.username == user.username) | (models.User.email == user.email)
    ).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username or email already registered")

    # Hash the password before storing it in the database
    hashed_password = utils.hash_password(user.password)

    # Create a new user instance with the provided data and hashed password
    new_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password,
        role=user.role
    )

    # Add the new user to the database and commit the transaction
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    # Return the value (excluding password)
    return {'id': new_user.id, 'username': new_user.username, 'email': new_user.email, 'role': new_user.role}

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # Find the user in the database
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username")

    # Verify the password
    if not utils.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid password")

    # Create an access token
    token_data = {"sub": user.username, 'role': user.role} 
    token = create_access_token(token_data)
    return {"access_token": token, "token_type": "bearer"}

def get_current_user(token: str = Depends(OAuth2PasswordBearer(tokenUrl="login")), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        # Decode the JWT token to get the payload
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        role: str = payload.get("role")
        if username is None or role is None:    
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    return {"username": username, "role": role}

@app.get("/protected")
def protected_route(current_user: dict = Depends(get_current_user)):
    # This route is protected and requires a valid JWT token to access
    return {"message": f"Hello, {current_user['username']}! You have access to this protected route.", "role": current_user['role']}

def require_role(allowed_role: str):
    def role_checker(current_user: dict = Depends(get_current_user)):
        user_role = current_user.get('role')
        if user_role != allowed_role:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have access to this resource")
        return current_user
    return role_checker

@app.get("/profile")
def profile_route(current_user: dict = Depends(require_role(["user", "admin"]))):
    # This route is protected and requires the user to have the 'user' role
    return {"message": f"Profile, {current_user['username']}! You have access to this profile route.", "role": current_user['role']}

@app.get("/user/dashboard")
def user_dashboard(current_user: dict = Depends(require_role("user"))):
    # This route is protected and requires the user to have the 'user' role
    return {"message": f"User Dashboard, {current_user['username']}! You have access to this user dashboard.", "role": current_user['role']}

@app.get("/admin/dashboard")
def admin_dashboard(current_user: dict = Depends(require_role("admin"))):
    # This route is protected and requires the user to have the 'admin' role
    return {"message": f"Admin Dashboard, {current_user['username']}! You have access to this admin dashboard.", "role": current_user['role']}