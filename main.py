from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

# Create the FastAPI application instance.
# FastAPI automatically generates interactive Swagger UI docs at /docs.
app = FastAPI(
    title="Quest API",
    description="A simple beginner-friendly FastAPI backend for managing quests.",
    version="1.0.0",
)


# Define the input data model for creating a quest.
# Pydantic automatically validates incoming JSON requests against this model.
class QuestCreate(BaseModel):
    name: str = Field(..., min_length=1, description="The name of the quest")
    # ge=1 means greater than or equal to 1; le=3 means less than or equal to 3.
    hearts: int = Field(..., ge=1, le=3, description="Quest hearts (must be between 1 and 3)")


# Define the full quest model, which includes the generated ID.
class Quest(BaseModel):
    id: int
    name: str
    hearts: int


# Define a standard response model for success responses.
class QuestResponse(BaseModel):
    message: str
    quest: Quest


# In-memory storage for quests (resets when the server restarts).
# The key is the quest ID (int) and the value is the Quest object.
quests_db: dict[int, Quest] = {}
next_quest_id: int = 1


# POST /quests -> Create a new quest
@app.post(
    "/quests",
    response_model=QuestResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new quest",
)
def create_quest(quest_data: QuestCreate):
    global next_quest_id

    # Create a Quest object with a unique auto-incremented ID
    new_quest = Quest(
        id=next_quest_id,
        name=quest_data.name,
        hearts=quest_data.hearts,
    )

    # Save the quest in our in-memory dictionary and increment the ID counter
    quests_db[next_quest_id] = new_quest
    next_quest_id += 1

    # Return a 201 Created success response with the created quest
    return {
        "message": "Quest created successfully",
        "quest": new_quest,
    }


# GET /quests/{quest_id} -> Retrieve a quest by its ID
@app.get(
    "/quests/{quest_id}",
    response_model=QuestResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a quest by ID",
)
def get_quest(quest_id: int):
    # Look up the quest in the dictionary
    quest = quests_db.get(quest_id)

    # If the quest does not exist, return an HTTP 404 Not Found error
    if quest is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Quest with ID {quest_id} not found",
        )

    # Return a 200 OK success response with the found quest
    return {
        "message": "Quest found",
        "quest": quest,
    }
