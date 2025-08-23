# Quoter

A small FastAPI service that generates shipping quotes for transporting Star Wars vehicles using suitable starships.

Given a list of vehicles and a travel distance (in MegaLights), the service:
- Calculates total cargo to transport (from the specified vehicles),
- Finds starships that can both fit the cargo and reach the distance (based on speed and consumables),
- Returns the cheapest starship (by crew cost over travel time), the fastest starship (by MGLT), and an upsell recommendation.

By default, the service uses a public Star Wars API mirror to fetch and cache starships and vehicles.

---

## Requirements
- Python 3.10+
- Dependencies listed in requirements.txt:
  - fastapi
  - uvicorn
  - pydantic
  - requests

Install with:

```
pip install -r requirements.txt
```

## Configuration

- BASE_API_URL: Optional environment variable to change the Star Wars API base URL.
  - Default: `https://swapi.bry.com.br/api`
  - Example values:
    - `https://swapi.bry.com.br/api` (default mirror used by this project)
    - `https://swapi.dev/api` (original SWAPI; note: at the time of writing, the original API's certificate was invalid)

Example usage on Linux/macOS:
```
export BASE_API_URL=https://swapi.dev/api
```
On Windows (PowerShell):
```
$env:BASE_API_URL = "https://swapi.dev/api"
```

## Running the service

From the project root:
```
uvicorn main:app --reload
```
This starts the API at http://localhost:8000.

On startup, the service fetches and caches starships and vehicles from the API (to reduce subsequent API calls).

## API

### POST /quote
Calculates and returns the cheapest and fastest starships for the given vehicles and distance, plus an optional upsell recommendation.

Request body:
```
{
  "vehicles_list": ["<vehicle name>", "<vehicle name>", ...],
  "distance": <integer distance in MegaLights>
}
```

Response 200 OK:
```
{
  "cheapest_starship": "<name>",
  "fastest_starship": "<name>",
  "upsell": "<name>" | null
}
```

- Cheapest is chosen by minimal operation cost = days_to_reach * crew * 100 credits.
- Fastest is chosen by highest MGLT.
- Upsell is normally the next best after the cheapest; if that is the Millennium Falcon, it skips it and takes the next one (the Falcon is never an upsell).

Response 400 Bad Request:
```
{
  "detail": "<error message>"
}
```
Possible error messages include:
- `Vehicle <name> not found` if an input vehicle name is unknown.
- `No possible starships found` if none can both fit the cargo and reach the distance.

### Examples
You can use the provided HTTP file with IDE HTTP client:
- test_main.http

Or use curl:
```
curl -X POST http://localhost:8000/quote \
  -H "Content-Type: application/json" \
  -d '{
        "vehicles_list": ["Snowspeeder", "Sand Crawler"],
        "distance": 12345
      }'
```

Example success response (values depend on live API data):
```
{
  "cheapest_starship": "<some ship>",
  "fastest_starship": "<some ship>",
  "upsell": "<some ship or null>"
}
```

Root endpoint:
- GET / returns `{ "message": "Please use POST /quote" }`.

## Notes on data and caching
- Data is fetched from the Star Wars API on first use and stored in in-process caches.
- Vehicles or starships with `unknown`/`none` critical fields are skipped when building caches.
- The service expects vehicle names that match the source API exactly.

## Development
- Main entrypoint: main.py (defines the FastAPI app and endpoints)
- Quote logic: quoter.py (request model, selection logic)
- Data fetching: swdata.py (data classes, API pagination, and caching)

## Testing locally
- Start the service: `uvicorn main:app --reload`
- Use test_main.http or curl examples above to exercise the API.

## License
This project is provided as-is, with no warranty.

## Author
Code written by Nathan Oliveira.
Documentation written by the JetBrains Junie agent, and edited by Nathan Oliveira.
