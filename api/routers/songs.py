# api/routers/songs.py
from fastapi import APIRouter, HTTPException
from typing import List
from db.mongodb import songs_collection
from models.song import SongResponse

router = APIRouter()

@router.get("/songs", response_model=List[SongResponse])
async def get_songs():
    """Get all songs for the current user"""
    # In production, this would filter by user_id from JWT token
    songs = await songs_collection.find().sort("created_at", -1).to_list(100)
    
    # Convert ObjectId to string and rename to id
    for song in songs:
        song["id"] = str(song["_id"])
        del song["_id"]
    
    return songs

@router.get("/songs/{song_id}", response_model=SongResponse)
async def get_song(song_id: str):
    """Get a specific song by ID"""
    from bson import ObjectId
    
    try:
        song = await songs_collection.find_one({"_id": ObjectId(song_id)})
    except:
        raise HTTPException(status_code=400, detail="Invalid song ID")
    
    if not song:
        raise HTTPException(status_code=404, detail="Song not found")
    
    song["id"] = str(song["_id"])
    del song["_id"]
    return song

@router.delete("/songs/{song_id}")
async def delete_song(song_id: str):
    """Delete a song"""
    from bson import ObjectId
    
    try:
        result = await songs_collection.delete_one({"_id": ObjectId(song_id)})
    except:
        raise HTTPException(status_code=400, detail="Invalid song ID")
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Song not found")
    
    return {"message": "Song deleted successfully"}
