import tkinter as tki
from basic_types import Point
from basic_shape import BasicShape
from PIL import ImageDraw

class FreeLine(BasicShape):
    def rawDrawFigureOnCanvas(self):
        if len(self._points) < 4:
            return None
        return self._canvas.create_line(self._points,
                             width=self._width, fill=self._color,smooth=1, tags=[self._tag])

    def setColor(self, color):
        self._color = color
        self._canvas.itemconfig(self._figure, fill=color)

    def setFillColor(self, fillcolor):
        self._fillcolor = fillcolor # no real sence for fillcolor in freeline
        pass

    def rawDrawFigureOnCanvasWhileMotion(self, mouse:Point):
        self._points.append(mouse._x)
        self._points.append(mouse._y)
        if len(self._points)  < 4:
            return None
        return self._canvas.create_line(self._points,
                              width=self._width, fill=self._color,smooth=1)
        
    def rawDraw(self, img, offsetX, offsetY):
        points_with_offset = self.add_offset(self._points, offsetX, offsetY)
        ImageDraw.Draw(img).line(points_with_offset,
                width=self._width,
                fill=self._color) # !! different attribute here: in other places its outline here its fill
        