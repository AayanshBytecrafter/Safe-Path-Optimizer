# Advanced Map UI and A* Algorithm Revamp

This plan details a major architectural upgrade to make the project visually stunning and technically advanced. We will replace the text-only output with a real, interactive map, and upgrade the backend A* algorithm to use true geographic distances for its heuristic.

## User Review Required

> [!IMPORTANT]
> **New Dependencies**: This upgrade uses `tkintermapview`, which embeds a real, interactive OpenStreetMap inside the desktop window. I have already initiated the installation of this package.
> 
> **A* Heuristic Upgrade**: Currently, the C++ algorithm uses a dummy heuristic function (`abs(a - b)`). To make the project truly advanced, I will upgrade the C++ backend to use the **Haversine formula**. This mathematical formula calculates the true "crow-flies" geographic distance between two latitude/longitude points on Earth, which is the mathematically correct and optimal heuristic for physical A* pathfinding.

## Proposed Changes

### 1. Data Flow & Overpass API Upgrade (`app.py`)

#### [MODIFY] [app.py](file:///c:/PBL/app.py)
- Update `fetch_places_from_api` to extract and store the `lat` (latitude) and `lon` (longitude) of every college and landmark.
- Update the subprocess communication protocol so the Python frontend sends the exact geographic coordinates of every node to the C++ backend.

### 2. C++ Algorithm Upgrade (`backend.cpp`)

#### [MODIFY] [backend.cpp](file:///c:/PBL/backend.cpp)
- Update the `Node` structure to store `double lat` and `double lon`.
- Replace the dummy `heuristic` function with the **Haversine Formula**, which accurately measures Earth surface distance using trigonometry. This makes the A* algorithm strictly admissible and optimal.
- Update the input parser in `main()` to read the incoming `lat` and `lon` values.

### 3. Interactive Map & UI Revamp (`app.py`)

#### [MODIFY] [app.py](file:///c:/PBL/app.py)
- Import and configure `tkintermapview`.
- Revamp the `setup_ui` layout:
  - Add a large, interactive map widget taking up a significant portion of the window.
  - Automatically center the map on the searched city.
  - Plot **Markers** (pins) on the map for all Colleges (e.g., Blue) and Landmarks (e.g., Red).
- **Algorithm Visualization**: Add a text block or label to the UI that explicitly displays the mathematical A* Heuristic function being used (Haversine).
- **Path Drawing**: When the user clicks "Find Safe Path", instead of just printing text, the app will draw a thick, colored **path line** directly onto the interactive map connecting the nodes!

## Verification Plan

### Automated Tests
- Recompile `backend.cpp` using `g++` to ensure the new Haversine math compiles correctly.

### Manual Verification
1. Launch the application.
2. Load "Dehradun" and verify that the interactive map appears and centers on the city with markers.
3. Input a source and destination, and execute the safe path.
4. Verify that the correct optimal path is highlighted graphically on the map itself.
