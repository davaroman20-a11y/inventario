from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import obtener_db
from core.models.usuario import Usuario
from core.schemas.schemas import TokenResponse, UsuarioCreate, UsuarioResponse
from core.security import crear_access_token, obtener_hash_password, verificar_password
from dependencias import requerir_gerente

router = APIRouter(prefix="/auth", tags=["Autenticacion"])


@router.post(
    "/registro",
    response_model=UsuarioResponse,
    status_code=status.HTTP_201_CREATED,
)
async def registrar_usuario(
    datos: UsuarioCreate,
    _usuario_actual: Usuario = Depends(requerir_gerente),
    db: AsyncSession = Depends(obtener_db),
):
    email = datos.email.strip().lower()
    existente = await db.execute(select(Usuario).where(Usuario.email == email))
    if existente.scalar_one_or_none() is not None:
        raise HTTPException(status_code=409, detail="Ya existe un usuario con ese email")

    nuevo_usuario = Usuario(
        email=email,
        nombre=datos.nombre,
        password_hash=obtener_hash_password(datos.password),
        rol=datos.rol,
    )
    db.add(nuevo_usuario)
    try:
        await db.commit()
        await db.refresh(nuevo_usuario)
    except IntegrityError as exc:
        await db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Ya existe un usuario con ese email",
        ) from exc
    return nuevo_usuario


@router.post("/login", response_model=TokenResponse)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(obtener_db),
):
    email = form_data.username.strip().lower()
    resultado = await db.execute(select(Usuario).where(Usuario.email == email))
    usuario = resultado.scalar_one_or_none()
    if usuario is None or not verificar_password(form_data.password, usuario.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenResponse(
        access_token=crear_access_token(usuario.email),
        token_type="bearer",
    )
