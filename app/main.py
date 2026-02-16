from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.models import Incidencia
from app.auth import crear_token, obtener_usuario_actual, usuario_fijo, password_fijo

app = FastAPI(title="API Incidencias")


class LoginRequest(BaseModel):
    usuario: str
    password: str


class IncidenciaCreate(BaseModel):
    titulo: str
    descripcion: str
    prioridad: str
    estado: str


@app.get("/incidencias")
def listar_incidencias(db: Session = Depends(get_db)):
    incidencias = db.query(Incidencia).all()
    return incidencias


@app.post("/login")
def login(datos: LoginRequest):
    if datos.usuario == usuario_fijo and datos.password == password_fijo:
        token = crear_token(datos.usuario)
        return {"access_token": token, "token_type": "bearer"}
    raise HTTPException(status_code=401, detail="Credenciales incorrectas")


@app.get("/me")
def obtener_me(usuario: str = Depends(obtener_usuario_actual)):
    return {"usuario": usuario}


@app.post("/incidencias")
def crear_incidencia(
    incidencia: IncidenciaCreate,
    db: Session = Depends(get_db),
    usuario: str = Depends(obtener_usuario_actual)
):
    nueva = Incidencia(
        titulo=incidencia.titulo,
        descripcion=incidencia.descripcion,
        prioridad=incidencia.prioridad,
        estado=incidencia.estado
    )
    db.add(nueva)
    db.commit()
    db.refresh(nueva)
    return nueva
