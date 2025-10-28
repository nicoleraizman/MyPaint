import pytest
import tkinter as tki

from basic_types import Point
from basic_shape import MULTI_POINT

from drawing_program import Drawing

@pytest.fixture
def app():
    draw = Drawing()
    return draw

class Event:
    x = 0
    y = 0

    def __init__(self,x:int,y:int):
        self.x = x
        self.y = y

    def __str__(self) -> str:
        return (str(self.x)+","+str(self.y))

# most basic test: create simple rectangle and select it
def test_select_rectangle(app:Drawing):
    
    assert app._current_tool == "rectangle"
    app.mouseDown(Event(1,1))

    app.mouseReleased(Event(10,10)) 

    res = app._canvas.find_all()
    assert len(res) == 1

    assert res[0] in app._shapesById
    ourShape = app._shapesById[res[0]]
    
    assert ourShape._color == app._pen_color
    assert ourShape._tag == 'Rectangle1'

    assert app._currentAction == None
    # select
    selectBtn:tki.Button = app._actions['select']
    selectBtn.invoke()
    assert app._currentAction == "select"

    assert ourShape._selected == False
    app.mouseDown(Event(5,5))
    app.mouseReleased(Event(5,5))
    assert ourShape._selected == True

def test_copy_paste_simple(app:Drawing):
    # check it work with empty canvas
    app.action_on_selection("paste")
    app.action_on_selection("cut")
    app.action_on_selection("copy")

    app.change_tool("rectangle")
    app.mouseDown(Event(1,1))
    app.mouseReleased(Event(10,10)) 
    assert len(app._shapesById.values()) == 1

    app.action_on_selection("paste")
    app.action_on_selection("cut")

    app.change_action("select")
    app.mouseDown(Event(1,1))
    app.mouseReleased(Event(5,5))

    assert len(app.getSelectedShapes()) == 1
    app.action_on_selection("copy")

    # chack that multiple paste copy object right
    app.action_on_selection("paste")
    app.action_on_selection("paste")
    app.action_on_selection("paste")

    assert len(app.getSelectedShapes()) == 1
    app.action_on_selection("cut")
    assert len(app.getSelectedShapes()) == 0
    
    app.action_on_selection("paste")
    assert len(app.getSelectedShapes()) == 1



# create poligon 
def test_polygon(app:Drawing):
    startX = 1
    startY = 1
    tool = "polygon"
    toolBtn:tki.Button = app._tools[tool]
    toolBtn.invoke()
    assert app._current_tool == tool
    
    app.mouseDown(Event(startX,startY))
    app.mouseDown(Event(startX+10,startY))
    app.mouseDown(Event(startX+10,startY+10))

    shape = app._currentShape
    app.mouseDoubleClick(Event(startX,startY+10))

    assert shape._figure != None
    assert shape._figure in app._shapesById
    assert len(shape._points) == 8

# test creation of all basic shapes
def test_simple_tools(app:Drawing):
    startX = 1
    startY = 1

    endX = 50
    endY = 50

    for tool in app._tools_names:
        assert tool in app._tools
        toolBtn:tki.Button = app._tools[tool]
        toolBtn.invoke()
        assert app._current_tool == tool

        app.mouseDown(Event(startX,startY))
        assert app._currentShape != None

        if app._currentShape.drawType() == MULTI_POINT:
            continue # tests it differently
        
        if app._current_tool == "text":
            continue # tests it differently

        app.motion(Event(startX+10,startY+10))
        app.motion(Event(startX+20,startY+20))
        if tool != "free_line":
            assert app._currentShape._dragFigure != None
        else:
            assert app._currentShape._dragFigure == None

        shape = app._currentShape
        app.mouseReleased(Event(endX,endY))
        
        assert shape._figure != None
        assert shape._figure in app._shapesById

        startX += 100
        startY += 100

        endX += 100
        endY += 100
    
    # now draw text. Itsdifferent
    app.change_tool("text")
    app.mouseDown(Event(startX,startY))
    app.motion(Event(startX+1,startY+1)) # mock mouse move
    app.mouseReleased(Event(startX,startY))
    assert app._currentShape._entry_widget != None
    assert app._currentShape != None

    textShape = app._currentShape
    app._currentShape._widget.insert(tki.END, 'nicnic')
    app.mouseDown(Event(startX+100,startY))
    app.mouseReleased(Event(startX+100,startY))
    assert app._currentShape == None

    assert textShape._color == app._pen_color
    assert textShape._text == 'nicnic'

    # test select text
    app.change_action("select")
    app.mouseDown(Event(startX,startY))
    app.mouseReleased(Event(startX,startY))
    assert textShape._selected
    assert len(app.getSelectedShapes()) == 1




# test many shapes with action like select, fill, erase, copy-paste, up-down
def test_draw_multiple(app:Drawing):
    startX = 1
    startY = 1

    endX = 50
    endY = 50

    i = 0
    for tool in app._tools_names:
        # first draw many shapes
        toolBtn:tki.Button = app._tools[tool]
        toolBtn.invoke()
        
        app.mouseDown(Event(startX,startY))
        
        if app._currentShape.drawType() == MULTI_POINT:
            app.mouseDown(Event(startX,startY))
            app.mouseDown(Event(startX+10,startY))
            app.mouseDown(Event(startX+10,startY+10))
            app.mouseDoubleClick(Event(startX,startY+10))
            continue # tests it differently
        
        if app._current_tool == "text":
            continue # tests it differently

        app.motion(Event(startX+10,startY+10))
        app.motion(Event(startX+20,startY+20))

        app.mouseReleased(Event(endX,endY))
        
        
        app.change_pen_color(app._colors_names[i % len(app._colors_names)])
        app.change_pen_width(i)
        startX += 100
        startY += 100

        endX += 100
        endY += 100
        i += 1

    i = 0
    for s in app._shapesById.values():
        app.change_action("select")
        
        if len(s._points) == 0:
            app.mouseReleased(Event(s._start._x, s._start._y))
            selected_shapes = app.getSelectedShapes()
            assert len(selected_shapes) == 1 # free line need different check
            assert s._selected
            assert s._selection != None
            app.action_on_selection("up")
            app.action_on_selection("down")
            app.action_on_selection("down")
            app.action_on_selection("down")
            app.action_on_selection("copy")
        else:
            app.mouseReleased(Event(s._points[0], s._points[1]))
            selected_shapes = app.getSelectedShapes()
            assert len(selected_shapes) == 1 # free line need different check
            assert s._selected
            assert s._selection != None
            app.action_on_selection("up")
            app.action_on_selection("down")
            app.action_on_selection("copy")


        app.change_pen_color(app._colors_names[i % len(app._colors_names)])
        app.change_pen_width(i)
        app.change_font_size(i)
        app.change_font_family('Arial')

        app.change_action("fill")

        if len(s._points) == 0:
            app.mouseDown(Event(s._start._x, s._start._y))
            assert s._fillcolor == app._pen_color
            assert app._canvas.itemcget(s._figure, "fill") == s._fillcolor
        i += 1

    app.change_eraser_size(4)
    shapes = app.filterOursShapes(app._canvas.find_all())
    for figure in shapes:
        app.change_action("erase")
        s = app._shapesById[figure]
        if len(s._points) == 0:
            shapesBefore = app.filterOursShapes(app._canvas.find_all())
            app.mouseDown(Event(s._start._x, s._start._y))
            for i in range(s._start._x, s._end._x, 1):
                app.motion(Event(i, i))
            app.mouseReleased(Event(s._start._x, s._start._y))
            shapesAfter = app.filterOursShapes(app._canvas.find_all())
            assert len(shapesAfter) < len(shapesBefore)
    
    app.change_action("reset")
    assert len(app._canvas.find_all()) == 0
    assert len(app._shapesById.values()) == 0

    app.action_on_selection("paste")
    assert len(app._shapesById.values()) == 1

    app.action_on_selection("cut")
    assert len(app._shapesById.values()) == 0

    app.action_on_selection("paste")
    assert len(app._shapesById.values()) == 1

# test more cases with selection - selecting many shapes
def test_selection(app:Drawing):
    startX = 1
    startY = 1

    endX = 50
    endY = 50

    app._current_tool = 'rectangle'

    for i in range(4):
        app.mouseDown(Event(startX,startY))

        app.mouseReleased(Event(endX,endY))

        startX += 100
        startY += 100

        endX += 100
        endY += 100

    app.change_action("select")
    app.shiftDown(None) # simulate Shift Key pressed
    shapesAfter = app.filterOursShapes(app._canvas.find_all())
    for figure in shapesAfter:
        s = app._shapesById[figure]
        app.mouseReleased(Event(s._start._x, s._start._y))

    selected_shapes = app.getSelectedShapes()
    assert len(selected_shapes) == len(shapesAfter)

    app.change_tool("text")
    selected_shapes = app.getSelectedShapes()
    assert len(selected_shapes) == 0

