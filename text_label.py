import tkinter as tki
from basic_types import Point
from basic_shape import BasicShape
from PIL import ImageDraw, ImageFont

class Text(BasicShape):
    _text = ""
    _font_family = ""
    _font_size = 12
    _entry_widget = None
    _widget = None

    def hasFont(self) -> bool:
        return True
    
    def setFont(self, family, size):
        self._font_family = family
        self._font_size = size
        font = (self._font_family, self._font_size, "bold")
        self._canvas.itemconfig(self._figure, font=font)
        (x1,y1,x2,y2) = self._canvas.bbox(self._figure)

        self._start = Point(x1,y1)
        self._end = Point(x2,y2)

    def setColor(self, color):
        self._color = color
        self._canvas.itemconfig(self._figure, fill=color)

    def setFillColor(self, fillcolor):
        self._fillcolor = fillcolor # no real sence for fillcolor in text
        pass

    def setWidth(self, width):
        pass # no width in text

    def createEntryWidget(self):
        self._widget = tki.Entry(self._canvas)
        
        self._entry_widget = self._canvas.create_window(self._start._x,# + (self._end._x - self._start._x) / 2 , 
                                                        self._start._y,# + (self._end._y - self._start._y) / 2, 
                                                        window=self._widget)
        
        self._widget.focus()
        return self._widget
    

    def rawDrawFigureOnCanvas(self):
        font = (self._font_family, self._font_size, "bold")
        return self._canvas.create_text(self._start._x,
                                        self._start._y,
                                        anchor="w",
                                        font=font, fill=self._color,
                                        text=self._text, tags=[self._tag])

    def rawDrawFigureOnCanvasWhileMotion(self, mouse:Point):
        return self._canvas.create_rectangle(self._start._x, self._start._y, mouse._x, mouse._y,width=1,
                                             dash=3,
                              fill=None, outline="grey")
    
    def rawDraw(self, img, offsetX, offsetY):
        font = ImageFont.load_default(size=self._font_size)
        #font = ImageFont.truetype(font=self._font_family+".ttf", size=self._font_size)
        points = [self._start._x, self._start._y]
        points_with_offset = self.add_offset(points, offsetX, offsetY)
        ImageDraw.Draw(img).text(points_with_offset,
                                 font=font,
                                 text=self._text,
                                 fill=self._color)
    