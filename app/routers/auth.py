'''
OAuth2PasswordRequestForm  →  FastAPI's built in login form
                           →  expects username and password fields
                           →  that's why we filter by .username not .email
                           →  OAuth2 standard uses "username" field name

403 FORBIDDEN              →  used instead of 404 for security
                           →  never tell attacker whether email exists or not
                           →  just say "invalid credentials" for both cases

same error message         →  "Invalid credentials" for both wrong email and wrong password. 
                                This is an intentional security decision

data={"user_id": user.id}  →  this is where user_id gets put into token
'''



from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from .. import schemas, database, models, utils, oauth2

router = APIRouter(
    tags = ["Authentication"]
)

@router.post("/login", response_model=schemas.Token)
def login(user_credentials: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.email == user_credentials.username).first()

    # if wrong email
    if not user: 
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Invalid Credentials")
    
    # if wrong password
    if not utils.verify_password(user_credentials.password, user.password):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Invalid Credentials")
    
    # create and return token
    access_token = oauth2.create_access_token(data = {"user_id": user.id})

    return {"access_token": access_token, "token_type": "bearer"}