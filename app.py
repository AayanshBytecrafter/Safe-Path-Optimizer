import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import subprocess
import os
import random
import urllib.request
import urllib.parse
import json
import tkintermapview
import math
import threading

# CustomTkinter Settings
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

class SafePathApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Safe Path Optimizer - Dehradun Edition")
        self.geometry("1200x800")
        self.minsize(900, 600)

        self.nodes = {}
        self.node_coords = {}
        self.edges = []
        self.node_counter = 1
        self.colleges = []
        self.landmarks = []

        self.setup_ui()
        # Automatically load Dehradun
        self.after(500, self.load_city)

    def setup_ui(self):
        # Create Main Layout (2 Columns: Controls and Map)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ------------------ LEFT FRAME (CONTROLS) ------------------
        self.left_frame = ctk.CTkFrame(self, width=380, corner_radius=0)
        self.left_frame.grid(row=0, column=0, sticky="nsew")
        self.left_frame.grid_rowconfigure(4, weight=1) # Make places list expand

        # Title
        self.title_label = ctk.CTkLabel(self.left_frame, text="Dehradun Safe Path", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # Places View (Listbox doesn't have a native CTk version yet, using standard tk but styled)
        self.places_label = ctk.CTkLabel(self.left_frame, text="Locations (Colleges & Landmarks):", font=ctk.CTkFont(size=14))
        self.places_label.grid(row=1, column=0, padx=20, pady=(10, 0), sticky="w")
        
        self.node_list = tk.Listbox(self.left_frame, bg="#2b2b2b", fg="#ffffff", selectbackground="#1f538d",
                                    relief="flat", highlightthickness=0, font=("Helvetica", 11))
        self.node_list.grid(row=2, column=0, padx=20, pady=5, sticky="nsew")
        self.node_list.bind('<<ListboxSelect>>', self.on_listbox_select)

        # Reload Button
        self.reload_btn = ctk.CTkButton(self.left_frame, text="↻ Reload Data", command=self.load_city, fg_color="#333333", hover_color="#555555")
        self.reload_btn.grid(row=3, column=0, padx=20, pady=5, sticky="ew")

        # Pathfinding Section
        self.path_frame = ctk.CTkFrame(self.left_frame)
        self.path_frame.grid(row=5, column=0, padx=20, pady=20, sticky="ew")
        
        ctk.CTkLabel(self.path_frame, text="Source Place:", font=ctk.CTkFont(size=13)).pack(anchor="w", padx=10, pady=(10,0))
        self.src_entry = ctk.CTkEntry(self.path_frame, placeholder_text="e.g. Graphic Era University")
        self.src_entry.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(self.path_frame, text="Destination Place:", font=ctk.CTkFont(size=13)).pack(anchor="w", padx=10)
        self.dest_entry = ctk.CTkEntry(self.path_frame, placeholder_text="e.g. Clock Tower")
        self.dest_entry.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(self.path_frame, text="Minimum Safety Score (0.0 to 1.0):", font=ctk.CTkFont(size=13)).pack(anchor="w", padx=10)
        self.safety_entry = ctk.CTkEntry(self.path_frame)
        self.safety_entry.insert(0, "0.7")
        self.safety_entry.pack(fill="x", padx=10, pady=5)

        self.run_btn = ctk.CTkButton(self.path_frame, text="Find Safe Route", font=ctk.CTkFont(weight="bold"), fg_color="#28a745", hover_color="#218838", command=self.run)
        self.run_btn.pack(fill="x", padx=10, pady=15)

        # Output Text Box
        self.output = ctk.CTkTextbox(self.left_frame, height=120, font=ctk.CTkFont(family="Courier", size=12))
        self.output.grid(row=6, column=0, padx=20, pady=(0, 20), sticky="ew")
        self.output.insert("0.0", "Backend Output...\n")

        # ------------------ RIGHT FRAME (MAP) ------------------
        self.right_frame = ctk.CTkFrame(self, corner_radius=0)
        self.right_frame.grid(row=0, column=1, sticky="nsew")
        self.right_frame.grid_rowconfigure(0, weight=1)
        self.right_frame.grid_columnconfigure(0, weight=1)

        self.map_widget = tkintermapview.TkinterMapView(self.right_frame, corner_radius=0)
        self.map_widget.grid(row=0, column=0, sticky="nsew")
        # Explicitly set to Dehradun Coordinates immediately to prevent "random country" look
        self.map_widget.set_position(30.3165, 78.0322)
        self.map_widget.set_zoom(13)

        # OSRM Info Overlay
        info_text = "Advanced A* Engine\nHeuristic: Haversine Geo-Distance\nRouting: OSRM (Open Source Routing Machine)"
        self.info_label = ctk.CTkLabel(self.right_frame, text=info_text, bg_color="#ffffff", text_color="#111111", corner_radius=5, padx=10, pady=5)
        self.info_label.place(relx=0.98, rely=0.02, anchor="ne")

    def fetch_places_from_api(self):
        query = """
        [out:json][timeout:25];
        area[name="Dehradun"]->.searchArea;
        (
          node["amenity"~"university|college"](area.searchArea);
          node["tourism"~"attraction|museum|viewpoint"](area.searchArea);
          node["historic"](area.searchArea);
        );
        out 50;
        """
        url = 'https://overpass-api.de/api/interpreter'
        data = query.encode('utf-8')
        req = urllib.request.Request(url, data=data, headers={'User-Agent': 'SafePathOptimizer/2.0'})
        
        colleges = []
        landmarks = []
        try:
            with urllib.request.urlopen(req) as response:
                result = json.loads(response.read().decode('utf-8'))
                for element in result.get('elements', []):
                    tags = element.get('tags', {})
                    name = tags.get('name')
                    lat = element.get('lat')
                    lon = element.get('lon')
                    if not name or not lat or not lon:
                        continue
                    
                    place = {"name": name, "lat": lat, "lon": lon}
                    
                    if 'amenity' in tags and tags['amenity'] in ['university', 'college']:
                        if not any(c['name'] == name for c in colleges):
                            colleges.append(place)
                    else:
                        if not any(l['name'] == name for l in landmarks):
                            landmarks.append(place)
        except Exception as e:
            return None, None, str(e)
            
        return colleges[:10], landmarks[:15], None

    def on_listbox_select(self, event):
        selection = self.node_list.curselection()
        if not selection:
            return
        
        selected_text = self.node_list.get(selection[0])
        # Strip the prefix [Col] or [Lnd]
        if selected_text.startswith('[') and '] ' in selected_text:
            place_name = selected_text.split('] ', 1)[1]
        else:
            place_name = selected_text
            
        # Determine where to put it
        if not self.src_entry.get().strip():
            self.src_entry.insert(0, place_name)
        elif not self.dest_entry.get().strip():
            self.dest_entry.insert(0, place_name)
        else:
            # If both are filled, replace src and clear dest
            self.src_entry.delete(0, tk.END)
            self.src_entry.insert(0, place_name)
            self.dest_entry.delete(0, tk.END)

    def load_city(self):
        self.config(cursor="watch")
        self.update()

        # Lock to Dehradun
        self.map_widget.set_position(30.3165, 78.0322)
        self.map_widget.delete_all_marker()
        self.map_widget.delete_all_path()

        colleges_api, landmarks_api, error = self.fetch_places_from_api()
        
        self.config(cursor="")
        
        if error:
            messagebox.showerror("API Error", f"Failed to fetch data: {error}")
            return

        self.nodes.clear()
        self.node_coords.clear()
        self.edges.clear()
        self.colleges.clear()
        self.landmarks.clear()
        self.node_list.delete(0, tk.END)
        self.node_counter = 1

        college_names = colleges_api or []
        if not any(c['name'] == "Graphic Era University" for c in college_names):
            college_names.insert(0, {"name": "Graphic Era University", "lat": 30.2680182, "lon": 77.9961185})
            
        landmark_names = landmarks_api or []

        for place in college_names:
            name = place["name"]
            self.nodes[name] = self.node_counter
            self.node_coords[self.node_counter] = (place["lat"], place["lon"])
            self.colleges.append(name)
            self.node_list.insert(tk.END, f"[Col] {name}")
            self.map_widget.set_marker(place["lat"], place["lon"], text=name, marker_color_circle="#1f77b4", marker_color_outside="#1f77b4")
            self.node_counter += 1

        for place in landmark_names:
            name = place["name"]
            self.nodes[name] = self.node_counter
            self.node_coords[self.node_counter] = (place["lat"], place["lon"])
            self.landmarks.append(name)
            self.node_list.insert(tk.END, f"[Lnd] {name}")
            self.map_widget.set_marker(place["lat"], place["lon"], text=name, marker_color_circle="#d62728", marker_color_outside="#d62728")
            self.node_counter += 1

        # Generate realistic graph edges
        via_index = 0
        for i in range(len(college_names)):
            for j in range(i + 1, len(college_names)):
                col_a = college_names[i]["name"]
                col_b = college_names[j]["name"]
                
                if landmark_names:
                    via_place = landmark_names[via_index % len(landmark_names)]
                    via = via_place["name"]
                    via_index += 1

                    id_a = self.nodes[col_a]
                    id_via = self.nodes[via]
                    id_b = self.nodes[col_b]

                    d1 = round(haversine(self.node_coords[id_a][0], self.node_coords[id_a][1], self.node_coords[id_via][0], self.node_coords[id_via][1]), 2)
                    s1 = round(random.uniform(0.55, 1.0), 2)
                    self.edges.append((id_a, id_via, d1, s1))

                    d2 = round(haversine(self.node_coords[id_via][0], self.node_coords[id_via][1], self.node_coords[id_b][0], self.node_coords[id_b][1]), 2)
                    s2 = round(random.uniform(0.55, 1.0), 2)
                    self.edges.append((id_via, id_b, d2, s2))

    def fetch_osrm_route(self, path_coords):
        # Format coords for OSRM: lon,lat;lon,lat;lon,lat
        coord_strings = []
        for lat, lon in path_coords:
            coord_strings.append(f"{lon},{lat}")
        
        coord_str = ";".join(coord_strings)
        url = f"https://router.project-osrm.org/route/v1/driving/{coord_str}?overview=full&geometries=geojson"
        
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'SafePathOptimizer'})
            with urllib.request.urlopen(req) as response:
                data = json.loads(response.read().decode('utf-8'))
                if data.get('code') == 'Ok':
                    # Extract line geometry coordinates
                    geom_coords = data['routes'][0]['geometry']['coordinates']
                    # OSRM returns [lon, lat], we need (lat, lon)
                    formatted_path = [(lat, lon) for lon, lat in geom_coords]
                    return formatted_path
        except Exception as e:
            print(f"OSRM Routing failed: {e}")
        return path_coords # Fallback to straight lines if OSRM fails

    def run(self):
        src = self.src_entry.get().strip()
        dest = self.dest_entry.get().strip()

        if src.startswith('[') and '] ' in src:
            src = src.split('] ', 1)[1]
        if dest.startswith('[') and '] ' in dest:
            dest = dest.split('] ', 1)[1]

        if src not in self.nodes or dest not in self.nodes:
            messagebox.showerror("Error", "Source and Destination must be valid place names.\nCheck spelling — names are case-sensitive.")
            return

        try:
            min_safety = float(self.safety_entry.get())
            if not (0.0 <= min_safety <= 1.0):
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Min safety must be a number between 0.0 and 1.0.")
            return

        lines = []
        lines.append(str(len(self.nodes)))
        for name, nid in self.nodes.items():
            lat, lon = self.node_coords[nid]
            lines.append(f"{nid} {lat} {lon}")
            lines.append(name)
            
        lines.append(str(len(self.edges)))
        for f, t, d, s in self.edges:
            lines.append(f"{f} {t} {d} {s}")
            
        lines.append(f"{self.nodes[src]} {self.nodes[dest]} {min_safety}")
        input_data = "\n".join(lines) + "\n"

        backend = os.path.abspath(os.path.join(os.path.dirname(__file__), "backend.exe"))
        if not os.path.exists(backend):
            backend = os.path.abspath(os.path.join(os.path.dirname(__file__), "backend"))

        try:
            result = subprocess.run([backend], input=input_data, text=True, encoding="utf-8", errors="replace", capture_output=True, timeout=10)
            output = result.stdout.strip()
            if result.returncode != 0 or not output:
                output = result.stderr or "No output from backend."
        except FileNotFoundError:
            output = "ERROR: backend not found. Please compile backend.cpp"
        except subprocess.TimeoutExpired:
            output = "ERROR: Backend timed out."

        self.output.delete("0.0", tk.END)
        self.output.insert("0.0", output)

        # Draw path on map if successful
        if "Path found:" in output:
            try:
                # Output looks like: Path found: Place A -> Place B -> Place C
                path_str = output.split("Path found: ")[1].split("\n")[0].strip()
                node_names = [n.strip() for n in path_str.split("->")]
                
                # Retrieve standard point-to-point coordinates
                path_coords = []
                for n in node_names:
                    if n in self.nodes:
                        nid = self.nodes[n]
                        path_coords.append(self.node_coords[nid])
                
                self.map_widget.delete_all_path()
                
                # Thread to fetch OSRM route so UI doesn't freeze
                def draw_route():
                    actual_road_path = self.fetch_osrm_route(path_coords)
                    self.after(0, lambda: self.map_widget.set_path(actual_road_path, color="#E74C3C", width=5))
                    
                threading.Thread(target=draw_route, daemon=True).start()

            except Exception as e:
                print("Error drawing path:", e)

if __name__ == "__main__":
    app = SafePathApp()
    app.mainloop()