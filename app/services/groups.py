from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Application, Event, Group, User
from app.schemas.group import CreateGroupRequest, UserInput


class GroupNotFound(Exception):
    pass


class EventNotFound(Exception):
    pass


class MembershipConflict(Exception):
    pass


class GroupService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_group(self, data: CreateGroupRequest):
        try:
            async with self.db.begin():
                # Keep the referenced event alive until the transaction commits.
                event = await self.db.scalar(
                    select(Event).where(Event.id == data.event_id).with_for_update(read=True)
                )
                if event is None:
                    raise EventNotFound
                group = Group(**data.model_dump(exclude={"user"}), current_people_count=0)
                self.db.add(group)
                await self.db.flush()
                application = await self._add_member(group, data.user)
            return group, application
        except IntegrityError as exc:
            self._handle_integrity_error(exc)

    async def join_group(self, group_id: int, user: UserInput):
        try:
            async with self.db.begin():
                # Serialize joins so concurrent requests cannot take the last place twice.
                group = await self.db.scalar(
                    select(Group).where(Group.id == group_id).with_for_update()
                )
                if group is None:
                    raise GroupNotFound
                application = await self._add_member(group, user)
            return group, application
        except IntegrityError as exc:
            self._handle_integrity_error(exc)

    async def _add_member(self, group: Group, user: UserInput):
        if group.max_people_count is not None and group.current_people_count >= group.max_people_count:
            raise MembershipConflict("Group is full")

        # Reuse existing users without overwriting their profile. ON CONFLICT also
        # handles simultaneous first applications by the same user.
        await self.db.execute(
            insert(User).values(**user.model_dump()).on_conflict_do_nothing(index_elements=[User.id])
        )
        application = Application(event_id=group.event_id, group_id=group.id, user_id=user.id)
        self.db.add(application)
        group.current_people_count += 1
        await self.db.flush()
        return application

    @staticmethod
    def _handle_integrity_error(exc: IntegrityError):
        # asyncpg exposes the violated constraint on the underlying driver error.
        cause = exc.orig.__cause__
        if getattr(cause, "constraint_name", None) == "uq_applications_event_user":
            raise MembershipConflict("User already has an application for this event") from exc
        raise exc
