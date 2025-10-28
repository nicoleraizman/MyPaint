import tkinter as tki
from basic_types import Point
from basic_shape import BasicShape
from PIL import ImageDraw

class Triangle(BasicShape):
    def rawDrawFigureOnCanvas(self):
        points = [self._start._x + (self._end._x - self._start._x) / 2, self._start._y,
                  self._end._x, self._end._y, 
                  self._start._x, self._end._y]
        return self._canvas.create_polygon(points,
                             width=self._width, fill=self._fillcolor, outline=self._color, tags=[self._tag])

    def rawDrawFigureOnCanvasWhileMotion(self, mouse:Point):
        points = [self._start._x + (mouse._x - self._start._x) / 2, self._start._y,
                  mouse._x, mouse._y, 
                  self._start._x, mouse._y]
        return self._canvas.create_polygon(points,width=self._width,
                                   fill='', outline=self._color)
        

    def rawDraw(self, img, offsetX, offsetY):
        pointsRaw = [self._start._x + (self._end._x - self._start._x) / 2, self._start._y,
                  self._end._x, self._end._y, 
                  self._start._x, self._end._y]
        points = self.add_offset(pointsRaw, offsetX, offsetY)
        ImageDraw.Draw(img).polygon(points,
                                    width=self._width,
                                    fill=self.getFillColorForDraw(),
                                    outline=self._color)