import tkinter as tk
from controller import EnvioController

if __name__ == "__main__":
    root = tk.Tk()
    app = EnvioController(root)
    root.mainloop()
