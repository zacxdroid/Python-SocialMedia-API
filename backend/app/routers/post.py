from .. import schemas
from fastapi import Body, FastAPI, Response, status, HTTPException, Depends, APIRouter
from .. import models
from .. import oauth2
from ..database import get_db
from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from typing import Optional, List


router = APIRouter(prefix="/posts", tags=['Posts'])

# CRUD Operations
@router.get("/", response_model=List[schemas.PostVotes])  #Retrieve all posts - GOOD
def get_posts(db: Session = Depends(get_db), current_user: int =  Depends(oauth2.get_current_user), 
              limit : int = 10, search: Optional[str] = ""):

    posts = db.query(
        models.Post,
        func.count(models.Vote.post_id).label("votes")
    ).join(
        models.Vote,
        models.Vote.post_id == models.Post.id,
        isouter=True
    ).group_by(
        models.Post.id
    ).filter(
        or_(
            models.Post.private == False,
            models.Post.owner_id == current_user.id
        )
    ).filter(
        models.Post.title.contains(search)
    ).limit(limit).all()
    
    return posts

@router.get("/latest", response_model=schemas.PostVotes) #Retrieve the latest post - GOOD
def get_latest_post(db: Session = Depends(get_db), current_user: int =  Depends(oauth2.get_current_user)):

    post = db.query(
        models.Post,
        func.count(models.Vote.post_id).label("votes")
    ).join(
        models.Vote,
        models.Vote.post_id == models.Post.id,
        isouter=True
    ).group_by(
        models.Post.id
    ).filter(
        or_(
            models.Post.private == False,
            models.Post.owner_id == current_user.id
        )
    ).order_by(models.Post.id.desc()).first()

    return post

@router.get("/{id}", response_model=schemas.PostVotes) #Retrieve a specific post by ID - GOOD
def get_post(id: int, db: Session = Depends(get_db), current_user: int =  Depends(oauth2.get_current_user)): # FastAPI automatically converts the path parameter to an integer

   post = db.query(
           models.Post,
           func.count(models.Vote.post_id).label("votes")
       ).join(
           models.Vote,
           models.Vote.post_id == models.Post.id,
           isouter=True
       ).group_by(
           models.Post.id
       ).filter(
       models.Post.id == id,
       models.Post.private == False
        ).first()
   
   if not post:
       raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                           detail=f"post with id: {id} was not found")
   return post 

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.PostResponse) #Create a new post - GOOD
def create_post(post: schemas.PostCreate = Body(...), db: Session = Depends(get_db),
                current_user: int =  Depends(oauth2.get_current_user)):
    new_post = models.Post(owner_id=current_user.id, **post.dict())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post

@router.delete("/{id}", status_code = status.HTTP_204_NO_CONTENT) # Delete a post by its id - GOOD
def delete_post(id: int, db: Session = Depends(get_db),
                current_user: int =  Depends(oauth2.get_current_user)):
    post = db.query(models.Post).filter(models.Post.id == id)

    if post.first() == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Post with id: {id} does not exist")
    
    if post.first().owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Not authorized to perform requested action")
    
    post.delete(synchronize_session=False)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@router.put("/{id}", response_model=schemas.PostResponse) # Update a post by ID - 
def update_post(id: int, post: schemas.PostCreate = Body(...), db: Session = Depends(get_db),
                current_user: int =  Depends(oauth2.get_current_user)):
    post_query = db.query(models.Post).filter(models.Post.id == id)
    post_db = post_query.first()

    if post_db == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Post with id: {id} does not exist")
    if post_db.owner_id != current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="Not authorized to perform requested action")
    
    post_query.update(post.dict(), synchronize_session=False)
    db.commit()
    return post_query.first()

