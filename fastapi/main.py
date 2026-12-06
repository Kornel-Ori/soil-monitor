# uv run uvicorn main:app --reload
# ads1115 library: uv add adafruit-circuitpython-ads1x15


from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Form, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import Base, engine, get_db
from auth import verify_password, create_access_token, JWT_EXPIRE_MINUTES, CurrentUser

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

    return templates.TemplateResponse(
        request,
        "home.html",
        {
            "title": "Plant Soil Level",
            "plants": plants_list
        }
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

    return response
