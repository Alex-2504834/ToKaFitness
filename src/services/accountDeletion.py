from sqlalchemy import delete, or_, text
from sqlmodel import select
from models.users import Users, RetiredUserIds
from models.admins import Admins
from models.membership import Subscriptions, ProfilePictures
from models.userSettings import UserSettings
from models.preferences import AccessibilitySettings
from models.content import SavedArticles, ArticlePurchases
from models.bookings import Bookings
from models.plans import Plans, PlanItems
from models.social import Posts, Comments, Likes, PostImages, InlinePostImages
from services.profilePictures import pictureFolder
from services.auth import verifyPassword


def deleteUserAccount(session, userId, password):
    session.exec(text("BEGIN IMMEDIATE"))
    user = session.get(Users, userId)
    if user is None or not verifyPassword(password, user.password_hash):
        session.rollback()
        return False
    picture = session.get(ProfilePictures, userId)
    filename = picture.image if picture else None
    postIds = select(Posts.id).where(Posts.user_id == userId)
    planIds = select(Plans.id).where(Plans.user_id == userId)
    for model in (Comments, Likes):
        session.execute(delete(model).where(or_(model.user_id == userId, model.post_id.in_(postIds))))
    session.execute(delete(InlinePostImages).where(InlinePostImages.post_id.in_(postIds)))
    session.execute(delete(PostImages).where(PostImages.post_id.in_(postIds)))
    session.execute(delete(PlanItems).where(PlanItems.plan_id.in_(planIds)))
    for model in (Posts, Plans, Bookings, SavedArticles, ArticlePurchases, Subscriptions, ProfilePictures, UserSettings, AccessibilitySettings, Admins):
        session.execute(delete(model).where(model.user_id == userId))
    session.add(RetiredUserIds(user_id=userId))
    session.delete(user)
    session.commit()
    if filename and (pictureFolder / filename).resolve().parent == pictureFolder.resolve():
        (pictureFolder / filename).unlink(missing_ok=True)
    return True
