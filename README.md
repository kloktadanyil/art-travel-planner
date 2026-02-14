# Art Travel Planner 🎨

A REST API service built with FastAPI to plan travel itineraries based on art destinations.
Integrates with the **Art Institute of Chicago API** to validate artworks and fetch their titles automatically.

## Features
- **Create Travel Projects**: Manage different trips (e.g., "Paris 2026").
- **Add Artworks**: Add places to projects using Art Institute ID.
- **Auto-fetch Data**: Automatically retrieves artwork titles from external API.
- **Validation**: Prevents adding more than 10 places per project.
- **Safety**: Prevents deleting places that have been marked as visited.
- **Data Persistence**: Uses SQLite to store projects and places.
- **Documentation**: Automatic OpenAPI/Swagger docs included.

## Tech Stack
- **Python 3.10+**
- **FastAPI**
- **SQLAlchemy** (ORM)
- **Pydantic** (Data Validation)
- **Requests** (External API calls)

## How to Run

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
2. **Run the server:** 
  ```bash
uvicorn main:app --reload
Open Documentation:
Go to http://127.0.0.1:8000/docs to see all endpoints via Swagger UI.

2. **API Usage Example**  
1. Create a Project:
POST /projects/

JSON
{
  "name": "Chicago Trip",
  "description": "Visiting museums",
  "start_date": "2026-06-01"
}
2. Add a Place (Artwork):
POST /projects/{id}/places/

JSON
{
  "external_id": 129884,
  "notes": "Must see this masterpiece!"
}