from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ConcertBase(BaseModel):
    kudago_id: int
    artist_id: int
    title: str
    starts_at: datetime
    place_name: str
    latitude: float
    longitude: float
    event_url: str


class ConcertCreate(ConcertBase):
    pass


class Concert(ConcertBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
