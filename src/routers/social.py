from fastapi import APIRouter, Request, Form, HTTPException, File, UploadFile
from fastapi.responses import RedirectResponse, Response
from sqlmodel import select
from sqlalchemy.exc import IntegrityError
from database import SessionDep
from dependencies import RequiredUserDep, CurrentUserDep
from models.social import Posts, Comments, Likes, PostImages, InlinePostImages
from models.users import Users
from models.membership import ProfilePictures
from utils.responses import templates
from utils.guards import checkCsrf, cleanText
from services.postImages import preparePostImage
from utils.postFormatting import imageMarker, splitPost

router = APIRouter()


@router.get("/posts")
def posts(request: Request, session: SessionDep, user: CurrentUserDep):
    entries = session.exec(select(Posts).order_by(Posts.id.desc())).all()
    names = {item.id: item.name for item in session.exec(select(Users)).all()}
    comments = session.exec(select(Comments)).all()
    likes = session.exec(select(Likes)).all()
    inlineImages = {}
    for postId, position, alt in session.exec(select(InlinePostImages.post_id, InlinePostImages.position, InlinePostImages.alt)).all():
        inlineImages.setdefault(postId, {})[position] = alt
    postParts = {post.id: splitPost(post.body, inlineImages.get(post.id, {})) for post in entries}
    return templates.TemplateResponse(request=request, name="posts.html", context={"title": "Community", "entries": entries, "postParts": postParts, "names": names, "pictures": {item.user_id: item.image for item in session.exec(select(ProfilePictures)).all()}, "comments": comments, "likes": likes, "postImages": dict(session.exec(select(PostImages.post_id, PostImages.alt)).all())})


@router.post("/posts")
def createPost(request: Request, session: SessionDep, user: RequiredUserDep, body: str = Form(""), csrfToken: str = Form(...), pictures: list[UploadFile] = File(default=[]), imageAlts: list[str] = Form(default=[])):
    checkCsrf(request, csrfToken)
    body = body.strip()
    positions = [int(match.group(1)) for match in imageMarker.finditer(body)]
    if len(body) > 2000 or not body or len(pictures) > 8 or len(pictures) != len(imageAlts) or len(positions) > 8 or any(position > len(pictures) for position in positions) or any(len(alt) > 200 for alt in imageAlts):
        raise HTTPException(status_code=400, detail="Invalid post or image selection")
    images = {position: preparePostImage(pictures[position - 1].file) for position in set(positions)}
    post = Posts(user_id=user.id, body=body)
    session.add(post)
    session.flush()
    for position, image in images.items():
        session.add(InlinePostImages(post_id=post.id, position=position, image=image, alt=imageAlts[position - 1].strip() or "Image shared by the author"))
    session.commit()
    return RedirectResponse(url="/posts", status_code=303)


@router.get("/posts/{postId}/image/{position}")
def inlinePostImage(postId: int, position: int, session: SessionDep):
    item = session.get(InlinePostImages, (postId, position))
    if item is None:
        raise HTTPException(status_code=404)
    return Response(content=item.image, media_type="image/jpeg", headers={"X-Content-Type-Options": "nosniff"})


@router.get("/posts/{postId}/image")
def postImage(postId: int, session: SessionDep):
    item = session.get(PostImages, postId)
    if item is None:
        raise HTTPException(status_code=404)
    return Response(content=item.image, media_type="image/jpeg", headers={"X-Content-Type-Options": "nosniff"})


@router.post("/posts/{postId}/comment")
def createComment(request: Request, postId: int, session: SessionDep, user: RequiredUserDep, body: str = Form(...), csrfToken: str = Form(...)):
    checkCsrf(request, csrfToken)
    if session.get(Posts, postId) is None:
        raise HTTPException(status_code=404)
    session.add(Comments(post_id=postId, user_id=user.id, body=cleanText(body, 1000)))
    session.commit()
    return RedirectResponse(url=f"/posts#post-{postId}", status_code=303)


@router.post("/posts/{postId}/like")
def likePost(request: Request, postId: int, session: SessionDep, user: RequiredUserDep, csrfToken: str = Form(...)):
    checkCsrf(request, csrfToken)
    if session.get(Posts, postId) is None:
        raise HTTPException(status_code=404)
    like = session.exec(select(Likes).where(Likes.post_id == postId, Likes.user_id == user.id)).first()
    if like:
        session.delete(like)
    else:
        session.add(Likes(post_id=postId, user_id=user.id))
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
    return RedirectResponse(url=f"/posts#post-{postId}", status_code=303)


@router.post("/posts/{postId}/delete")
def deletePost(request: Request, postId: int, session: SessionDep, user: RequiredUserDep, csrfToken: str = Form(...)):
    checkCsrf(request, csrfToken)
    post = session.get(Posts, postId)
    if post is None or post.user_id != user.id:
        raise HTTPException(status_code=404)
    for model in (Comments, Likes, InlinePostImages):
        for item in session.exec(select(model).where(model.post_id == postId)).all():
            session.delete(item)
    image = session.get(PostImages, postId)
    if image:
        session.delete(image)
    session.flush()
    session.delete(post)
    session.commit()
    return RedirectResponse(url="/posts", status_code=303)
