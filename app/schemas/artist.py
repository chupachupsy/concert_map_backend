from pydantic import BaseModel, ConfigDict


class ArtistBase(BaseModel):
    name: str
    instagram_url: str | None = None
    telegram_url: str | None = None


class ArtistCreate(ArtistBase):
    pass


class Artist(ArtistBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
