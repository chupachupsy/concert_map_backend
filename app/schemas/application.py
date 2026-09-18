from pydantic import BaseModel, ConfigDict


class ApplicationBase(BaseModel):
    concert_id: int
    telegram_user_id: int
    purpose: str
    departure_city: str | None = None
    transport: str | None = None
    company_style: str
    group_id: int | None = None


class ApplicationCreate(ApplicationBase):
    pass


class Application(ApplicationBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
