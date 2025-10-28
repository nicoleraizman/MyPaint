import tkinter as tki
from basic_types import Point
from basic_shape import BasicShape

from PIL import Image, ImageDraw

class Rectangle(BasicShape):
    def rawDrawFigureOnCanvas(self):
        return self._canvas.create_rectangle(self._start._x, self._start._y, self._end._x, self._end._y,
                        width=self._width, fill=self._fillcolor, outline=self._color, tags=[self._tag])
       

    def rawDrawFigureOnCanvasWhileMotion(self, mouse:Point):
        return self._canvas.create_rectangle(self._start._x, self._start._y, mouse._x, mouse._y,width=self._width,
                              fill='', outline=self._color)
    
    def rawDraw(self, img, offsetX, offsetY):
        # when draw on image, coordinated should be adjusted for 'pillow' library
        x0 = self._start._x
        x1 = self._end._x

        y0 = self._start._y
        y1 = self._end._y

        if x0 > x1:
            x0 = self._end._x
            x1 = self._start._x
        if y0 > y1:
            y0 = self._end._y
            y1 = self._start._y

        points = [x0,y0,x1,y1]
        points_with_offset = self.add_offset(points, offsetX, offsetY)
        
        ImageDraw.Draw(img).rectangle(points_with_offset,
                      width=self._width,
                      fill=self.getFillColorForDraw(), 
                      outline=self._color)
