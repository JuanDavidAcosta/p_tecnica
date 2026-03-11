from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel
import secrets

app = FastAPI()

security = HTTPBasic()

# Usuario y contraseña
USUARIO_CORRECTO = "admin"
CLAVE_CORRECTA = "1234"

# Base de datos simulada
bd_compra = [
    {"marca": "Mercedez", "sucursal": 12, "aspirante": "Juan David Acosta"},
    {"marca": "Susuki",   "sucursal": 6,  "aspirante": "Julian Moreno"}
]

# Objeto/clase
class Compra(BaseModel):
    marca: str
    sucursal: int
    aspirante: str


# Autenticación
def verificar_usuario(credentials: HTTPBasicCredentials = Depends(security)):
    usuario_valido = secrets.compare_digest(credentials.username, USUARIO_CORRECTO)
    clave_valida = secrets.compare_digest(credentials.password, CLAVE_CORRECTA)

    if not (usuario_valido and clave_valida):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")
    
    return credentials.username


# Read
@app.get("/compra")
def leer_compra(usuario: str = Depends(verificar_usuario)):
    return {"lista de compradores": bd_compra}

# Create
@app.post("/compra")
def agregar_compra(new_compra: Compra, usuario: str = Depends(verificar_usuario)):
    bd_compra.append(new_compra.model_dump())
    return {"mensaje": "compra registrada", "compra registrada": new_compra}


# Update por aspirante
@app.put("/compra/aspirante/{aspirante_busca}")
def update_por_aspirante(
    aspirante_busca: str,
    aspirante_updt: Compra,
    usuario: str = Depends(verificar_usuario),
):
    for index, compra in enumerate(bd_compra):
        if compra["aspirante"] == aspirante_busca:
            bd_compra[index] = aspirante_updt.model_dump()
            return {"mensaje": "usuario actualizado", "usuario_actualizado": aspirante_updt}

    raise HTTPException(status_code=404, detail="Aspirante no encontrado")


# Delete por aspirante
@app.delete("/compra/aspirante/{aspirante_del}")
def eliminar_por_aspirante(aspirante_del: str, usuario: str = Depends(verificar_usuario)):
    for index, compra in enumerate(bd_compra):
        if compra["aspirante"] == aspirante_del:
            del bd_compra[index]
            return {"mensaje": "Compra eliminada", "eliminado": compra}

    raise HTTPException(status_code=404, detail="Aspirante no encontrado")