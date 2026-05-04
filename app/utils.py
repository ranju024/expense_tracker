'''
This file handles password hashing. 
CryptContext      →  sets up bcrypt as hashing algorithm
hash_password     →  takes plain password, returns hashed version
verify_password   →  compares plain password against stored hash
                  →  returns True or False
'''
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)