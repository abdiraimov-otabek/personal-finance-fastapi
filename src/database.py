from sqlmodel import Session, create_engine, select

from src.auth import crud
from src.config import settings
from src.auth.models import User
from src.auth.schemas import UserCreate

engine = create_engine(str(settings.DATABASE_URL))


def init_db(session: Session) -> None:
    user = session.exec(
        select(User).where(User.email == settings.FIRST_SUPERUSER)
    ).first()
    if not user:
        user_in = UserCreate(
            email=settings.FIRST_SUPERUSER,
            password=settings.FIRST_SUPERUSER_PASSWORD,
            is_superuser=True,
        )
        user = crud.create_user(session=session, user_create=user_in)
