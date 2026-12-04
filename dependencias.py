from fastapi import Depends, Header, HTTPException, Query
from fastapi.security import OAuth2PasswordBearer
from jwt import decode
from jwt.exceptions import InvalidTokenError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from core.database import obtener_db
from core.models.usuario import Usuario

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def obtener_usuario_actual(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(obtener_db),
) -> Usuario:
    try:
        payload = decode(
            token,
            settings.SECRET_KEY,
            algorithms=["HS256"],
            options={"require": ["exp", "sub"]},
        )
    except InvalidTokenError as exc:
        raise HTTPException(
            status_code=401,
            detail="Credenciales inválidas",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    email = payload["sub"]
    if not isinstance(email, str):
        raise HTTPException(
            status_code=401,
            detail="Credenciales inválidas",
            headers={"WWW-Authenticate": "Bearer"},
        )

    resultado = await db.execute(select(Usuario).where(Usuario.email == email))
    usuario = resultado.scalar_one_or_none()
    if usuario is None:
        raise HTTPException(
            status_code=401,
            detail="Credenciales inválidas",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return usuario


async def requerir_gerente(
    usuario: Usuario = Depends(obtener_usuario_actual),
) -> Usuario:
    if usuario.rol.casefold() != "gerente":
        raise HTTPException(status_code=403, detail="Acceso denegado: se requiere el rol Gerente")
    return usuario

async def verificar_api_key(x_api_key: str= Header(..., description="API Key secreta del taller")):
    if x_api_key != "Sena2026":
        raise HTTPException(status_code=401, detail="API Key inválida")
    return x_api_key

def parametros_paginacion(
        skip: int = Query(0, description="cuántos registros saltar"),
        limit: int = Query(10, description="límite de registros a devolver")
):
        return {"skip": skip, "limit": limit}

async def simular_base_datos():
    print("1. [DEPENDENCIA] abriendo la conexion con el json")
    yield "conexión simulada"
    print("3. [DEPENDENCIA] Cerrando archivo json y liberando memoria...")



async def verificar_gerente(x_role: str = Header(..., alias="X-Role", description="Rol del usuario: Gerente o Auditor")):
    if x_role != "Gerente":
        raise HTTPException(status_code=403, detail="Acceso denegado: se requiere el rol Gerente")
    return x_role



async def verificar_auditor(x_role: str = Header(..., alias="X-Role", description="Rol del usuario: Gerente o Auditor")):
    if x_role not in ("Gerente", "Auditor"):
        raise HTTPException(status_code=403, detail="Acceso denegado: se requiere el rol Gerente o Auditor")
    return x_role
