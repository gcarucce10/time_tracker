from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from app.schemas.user import UserCreate, UserOut, Token
from app.crud import user as user_crud
from app.auth.auth import create_access_token, get_db

router = APIRouter()

@router.post("/register", response_model=UserOut)
def register(user: UserCreate, db: Session = Depends(get_db)):
    '''Endpoint para registro de um novo usuário no banco de dados.'''
    existing = db.query(user_crud.User).filter(user_crud.User.email == user.email).first()
    # Checa se o email informado já existe no banco de dados
    if existing:
        raise HTTPException(status_code=400, detail="Email já registrado")
    # Cria o usuário no banco de dados, caso contrário
    return user_crud.create_user(db, user)

@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    '''Endpoint para log in de usuário na aplicação.'''
    user = user_crud.authenticate_user(db, form_data.username, form_data.password)
    # Verifica se o usuário existe e se a senha está correta (verificação da senha e usuário em authenticate_user)
    if not user:
        raise HTTPException(status_code=401, detail="Credenciais inválidas")

    # Do contrário, cria um token de acesso
    access_token = create_access_token(data={"sub": user.email})
    # Retorna esse token para autenticação do usuário
    return {"access_token": access_token, "token_type": "bearer"}