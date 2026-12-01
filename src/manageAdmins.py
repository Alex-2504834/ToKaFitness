from argparse import ArgumentParser
from sqlmodel import Session, select

from database import engine, createDatabaseAndTables
from models.admins import Admins
from models.users import Users


def manageAdmins():
    parser = ArgumentParser()
    parser.add_argument("action", choices=["grant", "revoke", "list"])
    parser.add_argument("userId", type=int, nargs="?")
    args = parser.parse_args()
    if args.action != "list" and args.userId is None:
        parser.error("A user ID is required")

    createDatabaseAndTables()
    with Session(engine) as session:
        if args.action == "list":
            for user in session.exec(select(Users).join(Admins, Admins.user_id == Users.id)).all():
                print(f"{user.id}: {user.name}")
            return

        user = session.get(Users, args.userId)
        if user is None:
            parser.error("User does not exist")

        admin = session.get(Admins, args.userId)
        if args.action == "grant" and admin is None:
            session.add(Admins(user_id=args.userId))
        elif args.action == "revoke" and admin is not None:
            session.delete(admin)

        session.commit()
        print(f"{args.action}: {args.userId}")


if __name__ == "__main__":
    manageAdmins()
