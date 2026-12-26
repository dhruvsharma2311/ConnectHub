
from datetime import datetime

from sqlalchemy import String, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base


class User_ORM(Base):

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    # posts represents the collection of posts belonging to this user
    posts: Mapped[list["Post_ORM"]] = relationship(
        back_populates="owner"
    )
    
    
class Post_ORM(Base):

    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )
    
    # ForeignKey("users.id") links each post to a user.
    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    # ondelete="CASCADE" configures the database foreign key
    # to delete dependent posts when their user is deleted.

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    # owner - provides access to the user who created the post.
    owner: Mapped["User_ORM"] = relationship(
        back_populates="posts"
    )
    # back_populates connects both sides of the ORM relationship.
    
    images: Mapped[list["Image_ORM"]] = relationship(
        back_populates="post",
        cascade="all, delete-orphan"
    )


class Image_ORM(Base):

    __tablename__ = "post_images"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    image_url: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )

    public_id: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False
    )

    post_id: Mapped[int] = mapped_column(
        ForeignKey("posts.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    post: Mapped["Post_ORM"] = relationship(
        back_populates="images"
    )

