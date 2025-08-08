from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class User(Base):
    # Colunas físicas dessa tabela no banco de dados
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)

    # Relacionamentos
    # Estabelece relacionamento do modelo User com modelo Project
    projects = relationship("Project", back_populates="owner")
    # Estabelece relacionamento do modelo User com modelo TimeEntry
    time_entries = relationship("TimeEntry", back_populates="user")

class Project(Base):
    # Colunas físicas dessa tabela no banco de dados
    __tablename__ = "projects"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    owner_id = Column(Integer, ForeignKey("users.id"))
    
    # Relacionamento entre Project e User (um usuário pode ter vários projetos)
    owner = relationship("User", back_populates="projects")
    # Relacionamento entre Project e Activity (uma atividade pode pertencer a apenas um projeto)
    activities = relationship("Activity", back_populates="project")

class Activity(Base):
    # Colunas físicas dessa tabela no banco de dados
    __tablename__ = "activities"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    project_id = Column(Integer, ForeignKey("projects.id"))

    # Relacionamento entre Activity e Project (uma atividade pertence a um projeto)
    project = relationship("Project", back_populates="activities")
    # Relacionamento entre Activity e TimeEntry (uma atividade pode ter várias entradas de tempo)
    time_entries = relationship("TimeEntry", back_populates="activity")

class TimeEntry(Base):
    # Colunas físicas dessa tabela no banco de dados
    __tablename__ = "time_entries"
    id = Column(Integer, primary_key=True, index=True)
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime, nullable=True)

    user_id = Column(Integer, ForeignKey("users.id"))
    activity_id = Column(Integer, ForeignKey("activities.id"))

    # Relacionamento entre TimeEntry e User/Activity (um usuário pode ter várias entradas de tempo e uma atividade pode ter várias entradas de tempo)
    user = relationship("User", back_populates="time_entries")
    # Relacionamento entre TimeEntry e Activity (uma entrada de tempo pertence a uma atividade)
    activity = relationship("Activity", back_populates="time_entries")