from sqlalchemy.orm import Session
from app.models.models import User
from app.schemas.user import UserCreate
from app.auth.auth import hash_password, verify_password

def create_user(db: Session, user: UserCreate):
    '''Cria um novo usuário no banco de dados.'''
    hashed_password = hash_password(user.password)
    db_user = User(username=user.username, email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def authenticate_user(db: Session, email: str, password: str):
    '''Autentica um usuário com base no email e senha fornecidos.'''
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user
