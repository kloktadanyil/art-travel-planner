from pydantic import BaseModel
from typing import List, Optional

class PlaceBase(BaseModel):
    external_id: int
    notes: Optional[str] = None

class PlaceCreate(PlaceBase):
    pass

class PlaceUpdate(BaseModel):
    notes: Optional[str] = None
    visited: Optional[bool] = None

class Place(PlaceBase):
    id: int
    project_id: int
    name: str 
    visited: bool

    class Config:
        from_attributes  = True


class ProjectBase(BaseModel):
    name: str
    description: Optional[str] = None
    start_date: Optional[str] = None

class ProjectCreate(ProjectBase):

    places: Optional[List[PlaceCreate]] = []

class Project(ProjectBase):
    id: int
    places: List[Place] = []

    class Config:
        from_attributes = True