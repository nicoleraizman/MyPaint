import tkinter as tk
from tkinter import colorchooser

class PaintingApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Painting Program")

 # Toolbar
        self._top_frame = tk.Frame(self.master)
        self._top_frame.pack(side=tk.TOP, fill=tk.X)

        self.toolbar = tk.Frame(self._top_frame, bd=1, relief=tk.RAISED)
        self.toolbar.pack(side=tk.TOP, fill=tk.X)

        self.toolbar1 = tk.Frame(self._top_frame, bd=1, relief=tk.RAISED)
        self.toolbar1.pack(side=tk.RIGHT, fill=tk.X)
        # Canvas for drawing
        self.canvas = tk.Canvas(self.master, bg="grey")
        self.canvas.pack(fill=tk.BOTH, expand=True)

       
        # Tools
        self.brush_button = tk.Button(self.toolbar, text="Brush", command=self.use_brush)
        self.brush_button.pack(side=tk.LEFT)

        self.color_button = tk.Button(self.toolbar, text="Color", command=self.choose_color)
        self.color_button.pack(side=tk.LEFT)

        self.brush_button1 = tk.Button(self.toolbar1, text="Brush", command=self.use_brush)
        self.brush_button1.pack(side=tk.LEFT)

        self.color_button1 = tk.Button(self.toolbar1, text="Color", command=self.choose_color)
        self.color_button1.pack(side=tk.LEFT)
        # Current tool
        self.current_tool = "brush"
        self.current_color = "black"

        # Binding events
        #self.canvas.bind("<B1-Motion>", self.draw)
        #self.master.bind("<Configure>", self.update_canvas_size)

    def use_brush(self):
        self.current_tool = "brush"

    def choose_color(self):
        color = colorchooser.askcolor()
        if color[1]:
            self.current_color = color[1]

    def draw(self, event):
        if self.current_tool == "brush":
            x1, y1 = (event.x - 3), (event.y - 3)
            x2, y2 = (event.x + 3), (event.y + 3)
            self.canvas.create_oval(x1, y1, x2, y2, fill=self.current_color, outline=self.current_color)

    def update_canvas_size(self, event):
        self.canvas.config(width=event.width, height=event.height)

def main():
    root = tk.Tk()
    app = PaintingApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()