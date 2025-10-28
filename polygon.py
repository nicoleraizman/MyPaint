import tkinter as tki
from basic_types import Point
from basic_shape import BasicShape, MULTI_POINT
from PIL import ImageDraw

class Polygon(BasicShape):
    def drawType(self):
        return MULTI_POINT
    
    def rawDrawFigureOnCanvas(self):
        return self._canvas.create_polygon(self._points,
                             width=self._width, fill=self._fillcolor, outline=self._color, tags=[self._tag])

    def rawDrawFigureOnCanvasWhileMotion(self, mouse:Point):
        points = self._points + [mouse._x, mouse._y]
        return self._canvas.create_line(points,
                              width=self._width, fill=self._color)
    
    def rawDraw(self, img, offsetX, offsetY):
        points_with_offset = self.add_offset(self._points, offsetX, offsetY)
        ImageDraw.Draw(img).polygon(points_with_offset,
                                    fill=self.getFillColorForDraw(), outline=self._color,
                                    width=self._width)
        
        

        