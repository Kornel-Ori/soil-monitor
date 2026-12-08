# uv run uvicorn main:app --reload

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Form, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from database import Base, engine, get_db
from auth import (
    verify_password,
    hash_password,
    create_access_token,
    JWT_EXPIRE_MINUTES,
    CurrentUser,
    get_optional_current_user
)

import models
from routers import plants, users, nodes, readings


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    await engine.dispose()


app = FastAPI(lifespan=lifespan)


# Routers
app.include_router(plants.router)
app.include_router(users.router)
app.include_router(users.auth_router)
app.include_router(nodes.router)
app.include_router(readings.router)


# Static files
app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


@app.get("/", include_in_schema=False)
@app.get("/about", include_in_schema=False)
async def about_page(
    request: Request,
    current_user: models.User | None = Depends(get_optional_current_user)
):
    return templates.TemplateResponse(
        request,
        "about.html",
        {"current_user": current_user}
    )


# Home page
@app.get("/home", include_in_schema=False, name="home")
async def home(
    request: Request,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Plant).where(
            models.Plant.user_id == current_user.id
        )
    )

    plants_list = result.scalars().all()

    reading_result = await db.execute(
        select(models.Reading)
        .join(models.Node)
        .join(models.Plant)
        .where(models.Plant.user_id == current_user.id)
        .options(selectinload(models.Reading.node))
        .order_by(models.Reading.recorded_at.desc())
        .limit(1)
    )

    reading = reading_result.scalar_one_or_none()

    return templates.TemplateResponse(
        request,
        "home.html",
        {
            "title": "Plant Soil Level",
            "plants": plants_list,
            "reading": reading,
            "current_user": current_user
        }
    )


# History page
@app.get("/history", include_in_schema=False)
async def history(
    request: Request,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.Reading)
        .join(models.Node)
        .join(models.Plant)
        .where(models.Plant.user_id == current_user.id)
        .options(selectinload(models.Reading.node))
        .order_by(models.Reading.recorded_at.desc())
        .limit(100)
    )

    readings = result.scalars().all()

    return templates.TemplateResponse(
        request,
        "history.html",
        {
            "title": "Reading History",
            "readings": readings,
            "current_user": current_user
        }
    )


# Login page
@app.get("/login", include_in_schema=False)
async def login_page(request: Request):
    return templates.TemplateResponse(
        request,
        "login.html",
    )


@app.post("/login", include_in_schema=False)
async def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    email = email.strip().lower()

    result = await db.execute(
        select(models.User).where(
            models.User.email == email
        )
    )

    user = result.scalar_one_or_none()

    if user is None or not verify_password(
        password, user.password_hash
    ):
        return templates.TemplateResponse(
            request,
            "login.html",
            {
                "error": "Incorrect email or password."
            },
            status_code=401
        )

    token = create_access_token(user.id)

    response = RedirectResponse("/home", status_code=303)

    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=JWT_EXPIRE_MINUTES * 60
    )

    return response


# Registration page
@app.get("/register", include_in_schema=False)
async def register_page(request: Request):
    return templates.TemplateResponse(
        request,
        "register.html"
    )


# Process registration
@app.post("/register", include_in_schema=False)
async def register(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    username = username.strip()
    email = email.strip().lower()

    if password != confirm_password:
        return templates.TemplateResponse(
        request,
        "register.html",
        {
            "error": "Passwords do not match."
        },
        status_code=400
    )

    if len(username) < 3 or len(username) > 50:
        return templates.TemplateResponse(
            request,
            "register.html",
            {
                "error": "Username must be between 3 and 50 characters."
            },
            status_code=400
        )

    if len(password) < 8 or len(password) > 72:
        return templates.TemplateResponse(
            request,
            "register.html",
            {
                "error": "Password must be between 8 and 72 characters."
            },
            status_code=400
        )

    result = await db.execute(
        select(models.User).where(
            (models.User.username == username) |
            (models.User.email == email)
        )
    )

    existing_user = result.scalar_one_or_none()

    if existing_user:
        return templates.TemplateResponse(
            request,
            "register.html",
            {
                "error": "Username or email is already registered."
            },
            status_code=400
        )

    new_user = models.User(
        username=username,
        email=email,
        password_hash=hash_password(password)
    )

    db.add(new_user)

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        return templates.TemplateResponse(
            request,
            "register.html",
            {
                "error": "Username or email is already registered."
            },
            status_code=400
        )

    return RedirectResponse("/", status_code=303)


# Logout
@app.get("/logout", include_in_schema=False)
async def logout():
    response = RedirectResponse("/", status_code=303)

    response.delete_cookie(
        key="access_token",
        httponly=True,
        secure=False,
        samesite="lax"
    )
    return response