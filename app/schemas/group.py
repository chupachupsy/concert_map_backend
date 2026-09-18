from pydantic import BaseModel, ConfigDict


class GroupBase(BaseModel):
    concert_id: int
    purpose: str
    departure_city: str | None = None
    transport: str | None = None
    company_style: str
    telegram_chat_id: int | None = None
    telegram_invite_url: str | None = None


class GroupCreate(GroupBase):
    pass


class Group(GroupBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
