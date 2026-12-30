import argparse

from sqlalchemy import select, update

from app.database import SessionLocal
from app.models.auth import User
from app.models.dataset import Dataset
from app.models.document import Document
from app.models.report_artifact import ReportArtifact


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Assign existing ownerless InsightForge data to one account."
    )
    parser.add_argument("--owner-email", required=True)
    parser.add_argument(
        "--confirm",
        action="store_true",
        help="Confirm that this account is authorized to receive all legacy data.",
    )
    args = parser.parse_args()
    if not args.confirm:
        parser.error("Pass --confirm after verifying the owner account and legacy data.")

    db = SessionLocal()
    try:
        user = db.scalar(
            select(User).where(User.email == args.owner_email.strip().lower())
        )
        if user is None:
            parser.error("The specified account does not exist.")
        dataset_ids = list(
            db.scalars(select(Dataset.id).where(Dataset.owner_id.is_(None))).all()
        )
        if not dataset_ids:
            print("No ownerless datasets found.")
            return

        dataset_count = db.execute(
            update(Dataset)
            .where(Dataset.id.in_(dataset_ids), Dataset.owner_id.is_(None))
            .values(owner_id=user.id)
        ).rowcount
        document_count = db.execute(
            update(Document)
            .where(Document.dataset_id.in_(dataset_ids), Document.owner_id.is_(None))
            .values(owner_id=user.id)
        ).rowcount
        report_count = db.execute(
            update(ReportArtifact)
            .where(ReportArtifact.dataset_id.in_(dataset_ids), ReportArtifact.owner_id.is_(None))
            .values(owner_id=user.id)
        ).rowcount
        db.commit()
        print(
            f"Assigned {dataset_count} datasets, {document_count} documents, "
            f"and {report_count} reports to {user.email}."
        )
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
