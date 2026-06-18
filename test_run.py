import tkinter as tk
from app import SafePathApp
import traceback

root = tk.Tk()
app = SafePathApp(root)
app.city_var.set("Dehradun")
app.load_city()

if len(app.colleges) >= 2:
    app.src_entry.insert(0, app.colleges[0])
    app.dest_entry.insert(0, app.colleges[1])
    try:
        app.run()
        print("Run successful")
        print("Output:", app.output.get("1.0", tk.END))
    except Exception as e:
        print("Error during run:")
        traceback.print_exc()
else:
    print("Not enough colleges loaded.")
