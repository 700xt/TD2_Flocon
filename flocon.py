import tkinter as tk
from tkinter import messagebox, colorchooser
import math, time, json, os

# ----------------------
# Données A propos
# ----------------------
INFO = {
    "auteur": "Pierre Camus",
    "affiliation": "Polytech Dijon - Électronique IoT",
    "version": "1.0",
    "date": "15/09/2025"
}

HISTORY_FILE = "koch_history.json"

class KochApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Flocon de Koch - Tkinter")

        # Canevas
        self.canvas = tk.Canvas(root, width=700, height=600, bg="white")
        self.canvas.pack(side=tk.LEFT, padx=5, pady=5)

        # Panneau de contrôle
        control_frame = tk.Frame(root)
        control_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=80, pady=80)

        # Paramètres : ordre
        tk.Label(control_frame, text="Ordre fractale :").pack()
        self.order_var = tk.IntVar(value=3)
        tk.Spinbox(control_frame, from_=0, to=7, textvariable=self.order_var, width=5).pack()

        # Paramètres : vitesse (entier uniquement)
        tk.Label(control_frame, text="Vitesse (ms) :").pack()
        vcmd = (root.register(self.validate_int), "%P")
        self.speed_var = tk.StringVar(value="10")
        tk.Spinbox(control_frame, from_=1, to=500, textvariable=self.speed_var, validate="key", validatecommand=vcmd, width=5).pack()

        # Paramètres : couleur
        tk.Label(control_frame, text="Couleur :").pack()
        self.color_var = tk.StringVar(value="blue")
        tk.Entry(control_frame, textvariable=self.color_var, width=10).pack()
        tk.Button(control_frame, text="Choisir...", command=self.choose_color).pack(pady=2)

        # Boutons d'action
        tk.Button(control_frame, text="Exécuter", command=self.run).pack(fill=tk.X, pady=2)
        tk.Button(control_frame, text="Effacer", command=self.clear).pack(fill=tk.X, pady=2)
        tk.Button(control_frame, text="A propos", command=self.about).pack(fill=tk.X, pady=2)
        tk.Button(control_frame, text="Quitter", command=self.quit).pack(fill=tk.X, pady=2)

        # Historique
        tk.Label(control_frame, text="Historique :").pack()
        self.history_list = tk.Listbox(control_frame, height=80, width=80)
        self.history_list.pack(fill=tk.BOTH, expand=True)
        self.history_list.bind("<Double-1>", self.load_from_history)

        self.history = []
        self.load_history()

    def validate_int(self, P):
        return P.isdigit() or P == ""

    def choose_color(self):
        color = colorchooser.askcolor()[1]
        if color:
            self.color_var.set(color)

    def clear(self):
        self.canvas.delete("all")

    def about(self):
        messagebox.showinfo("A propos",
                            f"Auteur: {INFO['auteur']}\nAffiliation: {INFO['affiliation']}\n"
                            f"Version: {INFO['version']}\nDate: {INFO['date']}")

    def quit(self):
        if messagebox.askyesno("Quitter", "Voulez-vous vraiment quitter ?"):
            self.root.quit()

    def save_history(self, params):
        self.history.append(params)
        self.history_list.insert(tk.END, str(params))
        with open(HISTORY_FILE, "w") as f:
            json.dump(self.history, f)

    def load_history(self):
        if os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, "r") as f:
                self.history = json.load(f)
                for h in self.history:
                    self.history_list.insert(tk.END, str(h))

    def load_from_history(self, event):
        sel = self.history_list.curselection()
        if sel:
            params = self.history[sel[0]]
            self.order_var.set(params["order"])
            self.speed_var.set(params["speed"])
            self.color_var.set(params["color"])

    def run(self):
        self.clear()
        try:
            order = int(self.order_var.get())
            speed = int(self.speed_var.get())
            color = self.color_var.get()
        except ValueError:
            messagebox.showerror("Erreur", "Paramètres invalides")
            return

        params = {"order": order, "speed": speed, "color": color}
        self.save_history(params)

        # Taille et position du triangle de départ
        w, h = 600, 600
        size = 400
        x_center, y_center = w // 2, h // 2 + 150
        p1 = (x_center - size / 2, y_center)
        p2 = (x_center + size / 2, y_center)
        p3 = (x_center, y_center - size * math.sin(math.radians(60)))

        # Dessin des 3 côtés
        self.draw_koch(p1, p2, order, speed, color)
        self.draw_koch(p2, p3, order, speed, color)
        self.draw_koch(p3, p1, order, speed, color)

    def draw_koch(self, p1, p2, order, speed, color):
        if order == 0:
            self.canvas.create_line(p1[0], p1[1], p2[0], p2[1], fill=color)
            self.canvas.update()
            time.sleep(speed / 1000)
        else:
            x1, y1 = p1
            x5, y5 = p2
            dx = (x5 - x1) / 3
            dy = (y5 - y1) / 3
            x2, y2 = x1 + dx, y1 + dy
            x3, y3 = 0.5 * (x1 + x5) + math.sqrt(3) * (y1 - y5) / 6, 0.5 * (y1 + y5) + math.sqrt(3) * (x5 - x1) / 6
            x4, y4 = x1 + 2 * dx, y1 + 2 * dy
            self.draw_koch((x1, y1), (x2, y2), order - 1, speed, color)
            self.draw_koch((x2, y2), (x3, y3), order - 1, speed, color)
            self.draw_koch((x3, y3), (x4, y4), order - 1, speed, color)
            self.draw_koch((x4, y4), (x5, y5), order - 1, speed, color)

if __name__ == "__main__":
    root = tk.Tk()
    app = KochApp(root)
    root.mainloop()