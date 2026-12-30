from backend.app.db.database import SessionLocal
from backend.app.services.workspace_service import (
    get_or_create_default_workspace,
)


def main():

    with SessionLocal() as db:

        workspace = get_or_create_default_workspace(db)

        print("===== CLOUDGUARD WORKSPACE =====")
        print("Workspace ID:", workspace.id)
        print("Workspace Name:", workspace.name)
        print("Description:", workspace.description)
        print("Active:", workspace.is_active)
        print("Created At:", workspace.created_at)

        print("\nSUCCESS: Default workspace initialized.")


if __name__ == "__main__":
    main()
