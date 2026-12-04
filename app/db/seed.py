import logging

from app.core.config import settings
from app.core.security import hash_password
from app.db.database import AsyncSessionLocal
from app.models import AdminUser
from app.repositories import BaseRepository


logger = logging.getLogger(__name__)


async def seed_super_admin():

    async with AsyncSessionLocal() as db:

        try:
            admin_repo = BaseRepository(db, AdminUser)

            # Check existing super admin
            existing_admin = await admin_repo.find_one(
                is_superadmin=True
            )
            

            if existing_admin:
                logger.info("Super admin already exists.")
                return

            # Check email availability
            existing_user = await admin_repo.find_one(
                email=settings.admin_email
            )

            if existing_user:
                raise ValueError(
                    "Admin email already belongs to another user."
                )

            # Create super admin
            admin_create = await admin_repo.create(
                full_name=settings.admin_full_name,
                email=settings.admin_email,
                password_hash=hash_password(settings.admin_initial_password),
                is_active=True,
                is_superadmin=True,
            )
                
            await db.commit()

            logger.info("Super admin created successfully.")

        except Exception:
            await db.rollback()
            logger.exception("Super admin seeding failed.")
            raise