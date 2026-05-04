'''
prefix="/users"          →  all routes here start with /users
tags=["Users"]           →  groups routes in /docs
409 CONFLICT             →  when email already exists
model_dump()             →  Pydantic v2 way of converting schema to dict
**user.model_dump()      →  unpacks dict as keyword arguments to model
db.add()                 →  stages new record
db.commit()              →  saves to database
db.refresh()             →  refreshes object with database generated values like id
response_model           →  filters response through UserResponse schema
                         →  password never gets returned because it's not in UserResponse

Q. Why do we check if the user already exists before creating? Couldn't we just 
let the database throw an error since email has unique=True?    
Ans=> 
Check first   →  better error messages
              →  correct HTTP status codes
              →  you control what client sees
              →  cleaner API behavior

Let DB fail   →  one less query
              →  but ugly errors
              →  wrong status codes
              →  exposes database internals                     
'''

from fastapi import APIRouter, Depends, status, HTTPException
from .. import schemas, database, models, utils
from sqlalchemy.orm import Session

router = APIRouter(prefix="/users", tags=["Users"])

# create a new user
@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.UserResponse)
def create_user(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    # check for existing user
    existing_user = db.query(models.User).filter(models.User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"User with id = {existing_user.id} already exists.")
    
    hashed_password = utils.hash_password(user.password)
    user.password = hashed_password

    new_user = models.User(**user.model_dump())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

# get user
@router.get("/{id}", response_model=schemas.UserResponse)
def get_user(id: int, db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.id == id).first()
    if user == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with id = {id} wasn't found")
    return user 