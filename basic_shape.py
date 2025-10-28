import tkinter as tki
import typing
from basic_types import Point

# types for shapes: currently we have only one special : poligon is MULTI_POINT
SIMPLE = "simple"
MULTI_POINT = "multi_point"

# global counter to create every figure with unique tag
idCounter:int = 0

class BasicShape:
    ''' basic class for all other shapes in our paint app '''
    def __init__(self, canvas:tki.Canvas, width:int, color:str, start:Point, end:Point):
        self._width = width
        self._color = color
        self._fillcolor = ''
        self._start = start
        self._end = end
        self._selected = False

        self._canvas = canvas
        self._figure = None

        self._selection = None
        self._dragFigure = None
        
        self._points = []
        self._tag = None
        self._tag = self.makeId()
    
    def __getstate__(self):
        # we need to alter default function to prevent copying complex attributes
        state = self.__dict__.copy()

        del state['_canvas']
        #del state['_tag']
        if '_widget' in state:
            del state['_widget']
        return state
    
    def makeId(self) -> str:
        global idCounter
        idCounter = idCounter + 1
        return self.__class__.__qualname__ + str(idCounter)
    
    def getFillColorForDraw(self):
        fill_color = self._fillcolor
        if fill_color == '':
            fill_color = None
        return fill_color
    
    def rawDraw(self, img, offsetX, offsetY):
        # this function must be implemented in children, for drawing on image for export
        pass

    def add_offset(self, points,  offsetX, offsetY):
        res = []
        for i in range(len(points)):
            if i % 2 == 0:
                res.append(points[i]-offsetX)
            else:
                res.append(points[i]-offsetY)
        return res

    def drawType(self):
        return SIMPLE
    
    def select(self):
        self._selected = True
        # draw something to show that shape is selected
        self.drawSelection()

    def unselect(self):
        self._selected = False
        self._canvas.delete(self._selection)

    # should return figure
    def rawDrawFigureOnCanvas(self):
        # this function must be implemented in children 
        # it draw actual pixels on canvas
        pass

    def rawDrawFigureOnCanvasWhileMotion(self, mouse:Point):
        # this function must be implemented in children 
        # it draw actual pixels on canvas when dragging the mouse
        pass

    def rawDrawSelectionFigureOnCanvas(self):
        w = self._width/2
        if len(self._points) > 0:
            (min, max) = self.findMinMax()
            self._selection = self._canvas.create_rectangle(min._x-w, min._y-w, max._x+w, max._y+w,
                                                            dash=3,
                                        fill=None, outline="blue")
        else:
            self._selection = self._canvas.create_rectangle(self._start._x-w-1, self._start._y-w-1, self._end._x+w, self._end._y+w,
                                                            dash=3,
                                        fill=None, outline="blue")


    def drawSelection(self):
        self.rawDrawSelectionFigureOnCanvas()

    def drawDuringMouseDrag(self, mouse:Point):
        if self._dragFigure != None:
            self._canvas.delete(self._dragFigure)

        self._dragFigure = self.rawDrawFigureOnCanvasWhileMotion(mouse)

    def draw(self, end:Point):
        self._end = end
        if self._dragFigure != None:
            self._canvas.delete(self._dragFigure)

        self._dragFigure = None
        
        self._figure = self.rawDrawFigureOnCanvas()
        
        return self._figure
    
    def redraw(self):
        
        if self._dragFigure != None:
            self._canvas.delete(self._dragFigure)

        old_figure = self._figure
        old_tag = self._tag
        self._tag = self.makeId()

        self._figure = self.rawDrawFigureOnCanvas()

        if old_figure != None:
            self._canvas.tag_lower(self._tag, old_tag)
            self._canvas.delete(old_figure)

        if self._selected:
            self._canvas.delete(self._selection)
            self.drawSelection()

        return self._figure
    
    def draw_with_selection(self):
        if self._tag == None:
            self._tag = self.makeId()

        self._figure = self.rawDrawFigureOnCanvas()

        if self._selected:
            self._canvas.delete(self._selection)
            self.drawSelection()
        

        return self._figure

    def hasFont(self) -> bool:
        return False
    
    def setColor(self, color):
        self._color = color
        self._canvas.itemconfig(self._figure, outline=color)

    def setFillColor(self, fillcolor):
        self._fillcolor = fillcolor
        self._canvas.itemconfig(self._figure, fill=fillcolor)

    def setWidth(self, width):
        self._width = width
        self._canvas.itemconfig(self._figure, width=self._width)

    def delete(self):
        if self._dragFigure != None:
            self._canvas.delete(self._dragFigure)
        if self._figure != None:
            self._canvas.delete(self._figure)
        if self._selected:
            self._canvas.delete(self._selection)

    def findMinMax(self) -> tuple:
        min = Point(10000, 10000)
        max = Point(-10000, -10000)


        for i in range(0,len(self._points),2):
            curX = self._points[i]
            curY = self._points[i+1]
            if curX > max._x:
                max._x = curX
            if curY > max._y:
                max._y = curY

            if curX < min._x:
                min._x = curX
            if curY < min._y:
                min._y = curY
        return (min, max)