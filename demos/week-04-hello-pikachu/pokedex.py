from itertools import count

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field

app = FastAPI(title="포켓몬 도감")
pokedex = [
    {"id": 1, "name": "피카츄"},
    {"id": 2, "name": "꼬부기"},
    {"id": 3, "name": "라이추"},
    {"id": 4, "name": "파이리"},
]
pokemon_ids = count(5)


class Pokemon(BaseModel):
    name: str = Field(min_length=1, max_length=30)


@app.get("/pokemon")
async def list_pokemon(name: str | None = None):
    return [entry for entry in pokedex if name is None or entry["name"] == name]


@app.post("/pokemon", status_code=201)
async def register_pokemon(pokemon: Pokemon):
    entry = {"id": next(pokemon_ids), "name": pokemon.name}
    pokedex.append(entry)
    return entry


def find_pokemon(pokemon_id: int):
    for entry in pokedex:
        if entry["id"] == pokemon_id:
            return entry
    raise HTTPException(status_code=404, detail="도감에 없는 포켓몬입니다.")


@app.put("/pokemon/{pokemon_id}")
async def replace_pokemon(pokemon_id: int, pokemon: Pokemon):
    entry = find_pokemon(pokemon_id)
    entry["name"] = pokemon.name
    return entry


@app.delete("/pokemon/{pokemon_id}", status_code=204)
async def delete_pokemon(pokemon_id: int):
    pokedex.remove(find_pokemon(pokemon_id))
    return Response(status_code=204)
