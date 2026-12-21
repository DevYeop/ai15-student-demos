from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="피카츄 도감")
pokedex = [{"id": 1, "name": "피카츄"}]


class Pokemon(BaseModel):
    name: str = Field(min_length=1, max_length=30)


@app.get("/pokemon")
def list_pokemon():
    return pokedex


@app.post("/pokemon", status_code=201)
def register_pokemon(pokemon: Pokemon):
    entry = {"id": len(pokedex) + 1, "name": pokemon.name}
    pokedex.append(entry)
    return entry
