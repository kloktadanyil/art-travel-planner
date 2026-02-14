from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
import requests
from typing import List

import models, schemas, database

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Art Travel Planner")
#  ДОПОМІЖНІ ФУНКЦІЇ
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

def check_artwork_exists(artwork_id: int):
    """
    Перевіряємо, чи існує такий ID в API Art Institute of Chicago.
    Якщо існує - повертаємо назву (title).
    Якщо ні - кидаємо помилку.
    """
    url = f"https://api.artic.edu/api/v1/artworks/{artwork_id}"
    response = requests.get(url)
    
    if response.status_code != 200:
        return None
    
    data = response.json()

    return data.get('data', {}).get('title')

#  API ENDPOINTS 

# Створюємо проект
@app.post("/projects/", response_model=schemas.Project)
def create_project(project: schemas.ProjectCreate, db: Session = Depends(get_db)):
    db_project = models.Project(
        name=project.name, 
        description=project.description,
        start_date=project.start_date
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

# Отримати проекти які є
@app.get("/projects/", response_model=List[schemas.Project])
def read_projects(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    projects = db.query(models.Project).offset(skip).limit(limit).all()
    return projects

# Додаємо місце до проекту
@app.post("/projects/{project_id}/places/", response_model=schemas.Place)
def create_place_for_project(
    project_id: int, 
    place: schemas.PlaceCreate, 
    db: Session = Depends(get_db)
):
    # знайти проект
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Перевірка 1 чи не більше 10 
    if len(db_project.places) >= 10:
        raise HTTPException(
            status_code=400, 
            detail="Cannot add more than 10 places to a project"
        )

    # Перевірка 2 (на існування обєкту)
    artwork_title = check_artwork_exists(place.external_id)
    if not artwork_title:
        raise HTTPException(
            status_code=404, 
            detail=f"Artwork with ID {place.external_id} not found in Art Institute API"
        )

    # Створюємо місце
    db_place = models.Place(
        **place.dict(), 
        project_id=project_id,
        name=artwork_title # Зберігаємо назву, яку дістали з API
    )
    db.add(db_place)
    db.commit()
    db.refresh(db_place)
    return db_place

# 4. Видалити місце 
@app.delete("/places/{place_id}")
def delete_place(place_id: int, db: Session = Depends(get_db)):
    db_place = db.query(models.Place).filter(models.Place.id == place_id).first()
    if not db_place:
        raise HTTPException(status_code=404, detail="Place not found")
    
    if db_place.visited:
        raise HTTPException(
            status_code=400, 
            detail="Cannot delete a place that has been visited"
        )

    db.delete(db_place)
    db.commit()
    return {"ok": True}

# Оновити статус місця 
@app.patch("/places/{place_id}", response_model=schemas.Place)
def update_place(place_id: int, place_update: schemas.PlaceUpdate, db: Session = Depends(get_db)):
    db_place = db.query(models.Place).filter(models.Place.id == place_id).first()
    if not db_place:
        raise HTTPException(status_code=404, detail="Place not found")

    if place_update.visited is not None:
        db_place.visited = place_update.visited
    if place_update.notes is not None:
        db_place.notes = place_update.notes
    
    db.commit()
    db.refresh(db_place)
    return db_place

# 6. Видалити проект (Заборонено, якщо є хоч одне відвідане місце)
@app.delete("/projects/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db)):
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found")

    for place in db_project.places:
        if place.visited:
            raise HTTPException(
                status_code=400, 
                detail="Cannot delete project because it contains visited places"
            )

    db.delete(db_project)
    db.commit()
    return {"ok": True}