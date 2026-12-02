from .. import utils
from fastapi import Body, FastAPI, Response, status, HTTPException, Depends, APIRouter
from .. import models
from .. import schemas
from ..database import get_db
from sqlalchemy.orm import Session

router = APIRouter(prefix="/users", tags=['Users'])

#USERS functionalities
@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.UserOut) #Create a user
def create_user(user: schemas.UserCreate = Body(...), db: Session = Depends(get_db)):

    user_exists = db.query(models.User).filter(models.User.email == user.email).first()
    if user_exists:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail=f"User with this email already exists")
    
    hashed_pwd = utils.hash(user.password)
    user.password = hashed_pwd

    new_user = models.User(**user.dict())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@router.get('/{id}', response_model=schemas.UserOut) #Get info user
def get_user(id: int, db: Session = Depends(get_db)):
    user= db.query(models.User).filter(models.User.id == id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"User with id: {id} was not found")
    return user 