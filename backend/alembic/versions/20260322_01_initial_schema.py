"""initial schema

Revision ID: 20260322_01
Revises: 
Create Date: 2026-03-22 18:10:00
"""

from alembic import op
import sqlalchemy as sa


revision = "20260322_01"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("full_name", sa.String(length=120), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("headline", sa.String(length=160), nullable=False, server_default="LinkedIn Personal Brand Builder"),
        sa.Column("primary_role", sa.String(length=160), nullable=True),
        sa.Column("current_company", sa.String(length=160), nullable=True),
        sa.Column("current_education", sa.String(length=220), nullable=True),
        sa.Column("avatar_url", sa.String(length=500), nullable=False, server_default="https://images.unsplash.com/photo-1542909168-82c3e7fdca5c?auto=format&fit=crop&w=240&q=80"),
        sa.Column("linkedin_url", sa.String(length=255), nullable=True),
        sa.Column("location", sa.String(length=120), nullable=False, server_default="Remote"),
        sa.Column("linkedin_member_id", sa.String(length=255), nullable=True),
        sa.Column("linkedin_access_token", sa.Text(), nullable=True),
        sa.Column("linkedin_refresh_token", sa.Text(), nullable=True),
        sa.Column("linkedin_token_expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("linkedin_connected", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("linkedin_connected_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("linkedin_profile_document_uploaded", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("linkedin_profile_document_path", sa.String(length=500), nullable=True),
        sa.Column("linkedin_about", sa.Text(), nullable=True),
        sa.Column("linkedin_skills", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_users_id", "users", ["id"], unique=False)
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "skills",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("category", sa.String(length=120), nullable=False, server_default="general"),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_skills_id", "skills", ["id"], unique=False)

    op.create_table(
        "posts",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("topic", sa.String(length=255), nullable=False),
        sa.Column("tone", sa.String(length=80), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("hashtags", sa.String(length=500), nullable=False, server_default=""),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_posts_id", "posts", ["id"], unique=False)

    op.create_table(
        "resumes",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("filename", sa.String(length=255), nullable=False),
        sa.Column("file_path", sa.String(length=500), nullable=False),
        sa.Column("extracted_text", sa.Text(), nullable=False, server_default=""),
        sa.Column("ats_score", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("keyword_gaps", sa.Text(), nullable=False, server_default=""),
        sa.Column("suggestions", sa.Text(), nullable=False, server_default=""),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_resumes_id", "resumes", ["id"], unique=False)

    op.create_table(
        "jobs",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("company", sa.String(length=255), nullable=False),
        sa.Column("location", sa.String(length=120), nullable=False),
        sa.Column("match_percent", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("missing_skills", sa.Text(), nullable=False, server_default=""),
        sa.Column("description", sa.Text(), nullable=False, server_default=""),
        sa.Column("apply_url", sa.String(length=1000), nullable=True),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_jobs_id", "jobs", ["id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_jobs_id", table_name="jobs")
    op.drop_table("jobs")
    op.drop_index("ix_resumes_id", table_name="resumes")
    op.drop_table("resumes")
    op.drop_index("ix_posts_id", table_name="posts")
    op.drop_table("posts")
    op.drop_index("ix_skills_id", table_name="skills")
    op.drop_table("skills")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_index("ix_users_id", table_name="users")
    op.drop_table("users")
