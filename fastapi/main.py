# uv run uvicorn main:app --reload
# ads1115 library: uv add adafruit-circuitpython-ads1x15


from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Form, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse

from sqlalchemy import select
<<<<<<< Updated upstream
from sqlalchemy.ext.asyncio import AsyncSession

from database import Base, engine, get_db
=======
<<<<<<< Updated upstream
from sqlalchemy.orm import Session
from database import get_db
>>>>>>> Stashed changes
from auth import verify_password, create_access_token, JWT_EXPIRE_MINUTES
=======
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from database import Base, engine, get_db
from auth import (verify_password, hash_password, create_access_token, JWT_EXPIRE_MINUTES, CurrentUser)
>>>>>>> Stashed changes

import models
from routers import plants, users, nodes, readings


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    # Shutdown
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
async def login_page(request: Request):
    return templates.TemplateResponse(
        request,
        "login.html",
        {"hide_navigation": True}
    )


@app.get("/home", include_in_schema=False, name="home")
<<<<<<< Updated upstream
async def home(request: Request):
=======
<<<<<<< Updated upstream
def home(request: Request):
=======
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

>>>>>>> Stashed changes
>>>>>>> Stashed changes
    return templates.TemplateResponse(
        request,
        "home.html",
        {"title": "Plant Soil Level"}
    )


@app.post("/login", include_in_schema=False)
async def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(models.User).where(models.User.email == email)
    )

    user = result.scalar_one_or_none()

    if user is None or not verify_password(password, user.password_hash):
        return templates.TemplateResponse(
            request,
            "login.html",
            {
                "hide_navigation": True,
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

<<<<<<< Updated upstream
    return response
=======
<<<<<<< Updated upstream
    return response
=======
    return response


@app.get("/register", include_in_schema=False)
async def register_page(request: Request):
    return templates.TemplateResponse(
        request,
        "register.html",
        {"hide_navigation": True}
    )


@app.post("/register", include_in_schema=False)
async def register(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    username = username.strip()
    email = email.strip().lower()

    if len(username) < 3 or len(username) > 50:
        return templates.TemplateResponse(
            request,
            "register.html",
            {
                "hide_navigation": True,
                "error": "Username must be between 3 and 50 characters."
            },
            status_code=400
        )

    if len(password) < 8 or len(password) > 72:
        return templates.TemplateResponse(
            request,
            "register.html",
            {
                "hide_navigation": True,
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
                "hide_navigation": True,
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
                "hide_navigation": True,
                "error": "Username or email is already registered."
            },
            status_code=400
        )

    return RedirectResponse("/", status_code=303)
>>>>>>> Stashed changes
>>>>>>> Stashed changes
