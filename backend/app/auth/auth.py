from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.schemas.user import TokenData
from app.models.models import User
from app.database import SessionLocal
from dotenv import load_dotenv
import os

load_dotenv()

ALGORITHM = "HS256" # Algoritmo de codificação hash do JWT
ACCESS_TOKEN_EXPIRE_MINUTES = 30 # Tempo de expiração do token de acesso em minutos
SECRET_KEY = os.getenv("SECRET_KEY") # Chave secreta para codificação do JWT

# Criação do contexto de criptografia para senhas 
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
# Configuração do esquema de autenticação OAuth2 (Autoriza o acesso via token)
# Torna desnecessário uso de usuario e senha 
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_db():
    # Função para obter uma sessão de banco de dados
    db = SessionLocal()
    try:
        # Retorna a sessão de banco de dados para uso
        yield db
    finally:
        # Garante que a sessão de banco de dados seja fechada após o uso
        db.close()

def hash_password(password: str):
    ''' Função para hashear uma senha usando bcrypt com JWT '''
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str):
    ''' Função para verificar uma senha hasheada usando bcrypt com JWT '''
    return pwd_context.verify(plain, hashed)

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    '''Cria um token de acesso JWT com base nos dados fornecidos e um tempo de expiração opcional.'''
    '''Esse token serve para autenticação do usuário sem necessidade de fornecer credenciais novamente.'''
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    '''Obtém o usuário atual com base no token de acesso fornecido.'''
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token inválido ou expirado",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
        token_data = TokenData(email=email)
    except JWTError:
        raise credentials_exception

    user = db.query(User).filter(User.email == token_data.email).first()
    if user is None:
        raise credentials_exception
    return user


