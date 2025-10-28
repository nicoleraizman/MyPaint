import tkinter as tki
from tkinter import ttk
from tkinter import filedialog as fd
import pickle
from PIL import Image, ImageTk, ImageDraw
from io import BytesIO

from basic_shape import MULTI_POINT, BasicShape
from circle import Circle
from rectangle import Rectangle
from triangle import Triangle
from polygon import Polygon
from free_line import FreeLine
from basic_types import Point
from text_label import Text

WIDTH = 800
HEIGHT = 400

class Drawing:

    def __init__(self):
        self._file_name = ""

        self._root = tki.Tk()
        self._root.title("Untitled")
        # compose ui: we have horozontal frames for buttons like 'save,...'; tools like 'rectangle'...
        # and buttons like select, cut/copy/paste

        self._menu_frame = tki.Frame(self._root)
        self._menu_frame.pack(anchor="w", side=tki.TOP,fill=tki.Y,expand=False)

        self._top_frame = tki.Frame(self._root)
        self._top_frame.pack(anchor="w", side=tki.TOP,fill=tki.Y,expand=False)

        self._text = tki.Frame(self._top_frame, bd=1, relief=tki.RAISED)
        self._text.pack(side=tki.LEFT,padx=5,fill=tki.Y,expand=True)

        self._tools_frame = tki.Frame(self._top_frame, bd=1, relief=tki.RAISED)
        self._tools_frame.pack(side=tki.LEFT,padx=5,fill=tki.Y,expand=True)

        self._colors_frame = tki.LabelFrame(self._top_frame, font=("Arial", 16, "bold"), foreground="black", text="color", bd=1, relief=tki.RAISED)
        self._colors_frame.pack(side=tki.RIGHT,padx=5,fill=tki.Y,expand=True)

        self._functions_frame = tki.Frame(self._root)
        self._functions_frame.pack(anchor="w",side=tki.TOP,fill=tki.Y,expand=False)

        self._functions = tki.LabelFrame(self._functions_frame, bd=1, relief=tki.RAISED)
        self._functions.pack(side=tki.RIGHT,padx=5,pady=5,fill=tki.X,expand=True)

        self._functions_on_select = tki.LabelFrame(self._functions_frame, bd=1, relief=tki.RAISED)
        self._functions_on_select.pack(side=tki.LEFT,padx=5,pady=5,fill=tki.X,expand=True)

        self._canvas = tki.Canvas(self._root, bg="white") #, width=WIDTH, height=HEIGHT)
        self._canvas.pack(expand=True, fill=tki.BOTH)

        # init here default values for painting
        self._pen_color = "grey"
        self._pen_width = 1
        self._eraser_width = 5
        self._lastMotionNoDragMouseEvent = None

        self._copied_shapes = None
        self._copied_shaped = []
        

        self.font_families = ["Arial", "Times New Roman", "Courier", "Verdana"]
        self._font_family = self.font_families[0]

        
        self._font_sizes = []
        for i in range(10,26,2):
            self._font_sizes.append(str(i))
        self._font_size = int(self._font_sizes[0])

        self._font = ("TkDefaultFont", self._font_size)  # Default font size

        self._eraser = None # figure for eraser
        self._currentShape = None
        self._current_tool = "rectangle"

        self._startMouseEvent = None
        self._endMouseEvent = None
        self._currentDragFigure = None
        self._currentAction = None 
        self._shiftPressed = False

        # to keep link figure on canvas <-> logical shape (BasicShape) use dict
        # the key is int id returned from canvas for every figure
        # and value is the object we created  with additional attributes like '_selected'
        self._shapesById = dict()

        # have dict to acces buttons by name
        self._colors = dict()
        self._tools = dict()
        self._actions = dict()
        self._actions_on_select = dict()
        
        #create actions relevant to files
        for file_action in ["new", "save", "open", "export"]:
            btn = tki.Button(self._menu_frame,text=file_action, bg="white", command= lambda a=file_action: self.action_on_file(a))
            btn.pack(side=tki.LEFT,padx=2,pady=2)

        colors = ["red", "yellow", "blue", "green", "orange", "black", "grey", "purple", "pink"]
        self._colors_names = colors
        for color in colors:
            btn = tki.Button(self._colors_frame, bg=color, command= lambda c=color: self.change_pen_color(c),height=2,width=2)
            btn.pack(side=tki.LEFT,padx=5)
            self._colors[color] = btn
            if color == self._pen_color:
                btn.focus()
        self._colors_frame.config(foreground=self._pen_color)


        self._slider = tki.Scale(self._colors_frame, from_ = 1, to = 20, orient="horizontal", label="pen width", command=self.change_pen_width)
        self._slider.pack(side=tki.LEFT)

        self._eraser_size = tki.Scale(self._colors_frame, from_ = 1, to = 20, orient="horizontal", label="eraser width", command=self.change_eraser_size)
        self._eraser_size.pack(side=tki.LEFT)
        
        self._tools_names = ["rectangle", "circle", "triangle","free line", "polygon"]
        for tool in self._tools_names:
            btn = tki.Button(self._tools_frame,text= tool, bg="white", command= lambda t=tool: self.change_tool(t))
            btn.pack(side=tki.LEFT,padx=2,pady=2)
            self._tools[tool] = btn

        btn = tki.Button(self._text,text="text", bg="white", command= lambda : self.change_tool("text"))
        btn.pack(padx=2,pady=2)
        self._tools["text"] = btn

        # Dropdown widget for font family
        self._font_var = tki.StringVar()
        self._font_dropdown = ttk.Combobox(self._text, textvariable=self._font_var, 
                                           values=self.font_families, state="readonly")
        self._font_dropdown.pack(padx=2,pady=2)
        self._font_dropdown.bind("<<ComboboxSelected>>", self.change_font_family)
        self._font_dropdown.set(self.font_families[0])  # Set default font family

        #Font size input
        self._font_size_var = tki.StringVar()
        self._font_size_var.set(str(self._font_size))
        self._font_size_input = ttk.Combobox(self._text, textvariable=self._font_size_var, 
                                             values=self._font_sizes, state="readonly")
        self._font_size_input.pack(padx=2,pady=2)
        self._font_size_input.bind("<<ComboboxSelected>>", self.change_font_size)

        for action in ["select", "erase", "fill"]:
            btn = tki.Button(self._functions,text= action, bg="white", command= lambda a=action: self.change_action(a))
            btn.pack(side=tki.LEFT,padx=2,pady=2)
            self._actions[action] = btn

        for action in ["reset"]:
            btn = tki.Button(self._functions,text= action, bg="white", command= lambda a=action: self.change_action(a))
            btn.pack(side=tki.RIGHT,padx=2,pady=2)
            self._actions[action] = btn

        for action_on_select in ["up", "down", "cut", "copy", "paste"]:
            btn = tki.Button(self._functions_on_select,text=action_on_select, bg="white", command= lambda a=action_on_select: self.action_on_selection(a))
            btn.pack(side=tki.LEFT,padx=2,pady=2)
            self._actions_on_select[action_on_select] = btn

        # main entry point: the program is based on handling mouse events
        self._canvas.bind("<B1-Motion>",self.motion) # happen when user drag using mouse
        self._canvas.bind("<Motion>",self.motionNoDrag) # used mostly in poligon 

        self._canvas.bind("<ButtonPress>",self.mouseDown)
        self._canvas.bind("<ButtonRelease>",self.mouseReleased)
        self._canvas.bind("<Double-Button-1>",self.mouseDoubleClick)

        self._root.bind("<KeyPress-Shift_L>",self.shiftDown)
        self._root.bind("<KeyPress-Shift_R>", self.shiftDown)
        self._root.bind("<KeyRelease-Shift_L>", self.shiftReleased)
        self._root.bind("<KeyRelease-Shift_R>", self.shiftReleased)

        self._root.bind('<Control-s>', self.save_file_on_controls)
        self._root.bind("<BackSpace>", self.do_delete) 
        self._root.bind("<Delete>", self.do_delete)

        btn:tki.Button = self._tools[self._current_tool]
        btn.configure(background="grey")
    
    def action_on_file(self, action):
        if action == "new":
            self._file_name = ''
            self._root.title("Untitled")
            self._canvas.delete("all")
            self._shapesById = dict()

        if action == "save":
            self.save_file()
        if action == "open":
            self.load_file()
        if action == "export":
            self.export_file()

    def change_font_family(self, event):
        self._font_family = self._font_var.get()
        if self._currentShape != None:
            self._currentShape._font_family = self._font_family

        for s in self.getSelectedShapes():
            if s.hasFont():
                s.setFont(self._font_family, self._font_size)
                

    def change_font_size(self, event):
        value = self._font_size_var.get()
        if value.isdigit():
            self._font_size = int(value)
        else:
            self._font_size_input.delete(0, tki.END)
        if self._currentShape != None:
            self._currentShape._font_size = self._font_size
        
        for s in self.getSelectedShapes():
            if s.hasFont():
                s.setFont(self._font_family, self._font_size)

    def shiftDown(self, e):
        self._shiftPressed = True
        
    def shiftReleased(self, e):
        self._shiftPressed = False

    def action_on_selection(self, action_on_select):
        figuresInCanvas = self._canvas.find_all()
        figuresInCanvas = self.filterOursShapes(figuresInCanvas)

        if action_on_select == "cut":
            selected = self.getSelectedShapes()
            selected_copy_str = pickle.dumps(selected)
            self._copied_shapes = pickle.loads(selected_copy_str)
            for s in self._copied_shapes:
                s._selected = False
                s._tag = None

            for s in selected:
                if s._figure in self._shapesById:
                    del self._shapesById[s._figure]
                else:
                    pass
                s.delete()

            return
        
        if action_on_select == "copy":
            
            selected = self.getSelectedShapes()

            selected_copy_str = pickle.dumps(selected)
            self._copied_shapes = pickle.loads(selected_copy_str)
            for s in self._copied_shapes:
                s._figure = None
                s._selected = False
                s._tag = None
            
            return
        
        if action_on_select == "paste" and self._copied_shapes != None and len(self._copied_shapes) > 0:
            DELTA = 10
            self.unselectAll()
            
            for s in self._copied_shapes:

                s._start._x += DELTA
                s._start._y += DELTA
                s._end._x += DELTA
                s._end._y += DELTA
                for i in range(len(s._points)):
                    s._points[i] = s._points[i] + DELTA
                s._figure = None
                s._selection = None
                s._tag = None

                s._canvas = self._canvas
                s._selected = True
                self.draw_shape_with_selection(s)

            # after paste, copy it again
            selected_copy_str = pickle.dumps(self._copied_shapes)
            self._copied_shapes = pickle.loads(selected_copy_str)
            for s in self._copied_shapes:
                s._figure = None
                s._selected = False
                s._tag = None

            return
            


        for figure in figuresInCanvas:
            ourShape:BasicShape = self._shapesById[figure]
            if not ourShape._selected:
                continue

            if action_on_select == "down":
                all_below = self._canvas.find_below(ourShape._tag)
                all_ours_below = self.filterOursShapes(all_below)
                if len(all_ours_below) == 0:
                    self._canvas.tag_lower(ourShape._tag)
                    continue

                first = all_ours_below[len(all_below)-1]
                shapeOfFirst:BasicShape = self._shapesById[first]
                self._canvas.tag_lower(ourShape._tag, shapeOfFirst._tag)
            if action_on_select == "up":
                all_above = self._canvas.find_above(ourShape._tag)
                all_ours_above = self.filterOursShapes(all_above)
                if len(all_ours_above) == 0:
                    self._canvas.tag_raise(ourShape._tag)
                    continue
                last = all_ours_above[0]
                shapeOfLast:BasicShape = self._shapesById[last]
                self._canvas.tag_raise(ourShape._tag, shapeOfLast._tag)

    def filterOursShapes(self, figures):
        res = []
        for f in figures:
            if f in self._shapesById:
                res.append(f)
        return res

    def resetTool(self):
        # when other tool selected, we unselect all, 
        # reset few variables
        self.unselectAll()
        if self._currentShape != None:
            if self._current_tool == "text" and self._currentShape._entry_widget != None:
                self._currentShape._canvas.delete(self._currentShape._entry_widget)

            if self._currentShape.drawType() == MULTI_POINT:
                newShapeFigure = self._currentShape.redraw()
                self._shapesById[newShapeFigure] = self._currentShape
        self._currentShape = None

    def change_tool(self, tool):
        self.resetTool()

        self._canvas.config(cursor="arrow")
        btn:tki.Button = self._tools[self._current_tool]
        btn.configure(background="white")

        self._current_tool = tool

        btn:tki.Button = self._tools[self._current_tool]
        btn.configure(background="grey")

        if self._currentAction in self._actions:
            action_btn:tki.Button = self._actions[self._currentAction]
            action_btn.configure(background="white")

        self._currentAction = ""

    def change_action(self, action):
        if action == "reset":
            self._canvas.delete("all")
            self._shapesById = dict()
            return

        if self._currentAction in self._actions:
            action_btn:tki.Button = self._actions[self._currentAction]
            action_btn.configure(background="white")

        self._currentAction = action
        action_btn:tki.Button = self._actions[self._currentAction]
        action_btn.configure(background="grey")

        if self._current_tool in self._tools:
            tool_btn:tki.Button = self._tools[self._current_tool]
            tool_btn.configure(background="white")

        self.resetTool()


    def addPointToMultiPointFigureAndRedraw(self, event):
        # we have special logic for poligon
        # it create figure on canvas by clicking instead of dragging
        if self._current_tool == None:
            return
        
        if self._currentShape != None:
            if self._currentShape.drawType() == MULTI_POINT:
                self._currentShape._points.append(event.x)
                self._currentShape._points.append(event.y)
                self._currentShape._end = Point(event.x, event.y)
                if self._currentShape._figure in self._shapesById:
                    del self._shapesById[self._currentShape._figure]
                
                newShapeFigure = self._currentShape.redraw()
                self._shapesById[newShapeFigure] = self._currentShape
                return

    def do_delete(self, event):
        # when deleting, delete both figure and shape 
        figure2delete = []
        for figure in self._shapesById.keys():
            shape = self._shapesById[figure]
            if shape._selected:
                figure2delete.append(figure)

        for figure in figure2delete:
            shape = self._shapesById[figure]
            del self._shapesById[figure]
            shape.delete()

    def motionNoDrag(self, event):
        # used when select is active
        self._lastMotionNoDragMouseEvent = event
        if self._currentAction == "select":
            if self.isEventInSelected(event):
                self._canvas.config(cursor="cross")
            else:
                self._canvas.config(cursor="arrow")
            return
       

        if self._currentShape == None:
            return
        
        # special case for poligon
        if self._currentShape.drawType() == MULTI_POINT:
            self._currentShape.drawDuringMouseDrag(Point(event.x, event.y))
            return

    # used only when drawing poligon
    # double click finishes creation of polygon
    def mouseDoubleClick(self, event):
        self.addPointToMultiPointFigureAndRedraw(event)
        self._currentShape = None

    def mouseDown(self, event):
        # when using erase tool, draw rectangle with defined size
        if self._currentAction == "erase":
            if self._eraser != None:
                self._canvas.delete(self._eraser)
            self._eraser = self._canvas.create_rectangle(event.x-self._eraser_width,
                                                           event.y-self._eraser_width,
                                                           event.x+self._eraser_width,
                                                           event.y+self._eraser_width, outline="grey")
            return
        
        if self._currentAction == "fill":
            shapesInCanvas = self.findByPoint(event)
            if len(shapesInCanvas) == 0:
                return
            firstShapeInSelection = shapesInCanvas[0]
            if firstShapeInSelection in self._shapesById:
                
                ourShape:BasicShape = self._shapesById[firstShapeInSelection]
                ourShape.setFillColor(self._pen_color)
                
                
            return
        
        if self._current_tool == "text" and self._currentShape != None and self._currentShape._entry_widget != None:
            self.finishtextCreation(None)
            return
         

        self._startMouseEvent = event
        if self._currentAction in self._actions:
            return
        
        # also for poligon points
        self.addPointToMultiPointFigureAndRedraw(event)

        if self._currentShape != None:
            return
        
        # here is creation of figures started
        if self._current_tool == "circle":
            self._currentShape = Circle(self._canvas, self._pen_width, self._pen_color, Point(event.x, event.y), Point(event.x, event.y))
        elif self._current_tool == "rectangle":
            self._currentShape = Rectangle(self._canvas, self._pen_width, self._pen_color, Point(event.x, event.y), Point(event.x, event.y))
        elif self._current_tool == "triangle":
            self._currentShape = Triangle(self._canvas, self._pen_width, self._pen_color, Point(event.x, event.y), Point(event.x, event.y))
        elif self._current_tool == "free line":
            self._currentShape = FreeLine(self._canvas, self._pen_width, self._pen_color, Point(event.x, event.y), Point(event.x, event.y))
        elif self._current_tool == "text":
            self._currentShape = Text(self._canvas, self._pen_width, self._pen_color, Point(event.x, event.y), Point(event.x, event.y))
            self._currentShape._font_size = self._font_size
            self._currentShape._font_family = self._font_family
        elif self._current_tool == "polygon":
            self._currentShape = Polygon(self._canvas, self._pen_width, self._pen_color, Point(event.x, event.y), Point(event.x, event.y))
            self._currentShape._points.append(event.x)
            self._currentShape._points.append(event.y)
        else:
            return
    
    def getSelectedShapes(self):
        res = []
        for shape in self._shapesById.values():
            if shape._selected:
                res.append(shape)
        return res
    
    # check if point is on some figure,
    # inside rectangle around some figure
    def isEventInSelected(self, event):
        x = event.x
        y = event.y
        selection = self.findByPoint(event)
        for selectedFigure in selection:
            if not selectedFigure in self._shapesById:
                continue

            shape = self._shapesById[selectedFigure]
            if not shape._selected:
                continue
            (x1,y1,x2,y2) = self._canvas.bbox(selectedFigure)
            if x >= x1 and x <= x2 and y >= y1 and y <= y2:
                return True

        return False
        
    def motion(self, event):
        # central function to handle mouse motion event on drag
        # when erase, delete objects under mouse coordinates
        # when drawing, acts depending on what figure should be created
        if self._currentAction == "erase":
            if self._eraser != None:
                self._canvas.delete(self._eraser)

            shapesInCanvas = self._canvas.find_overlapping(event.x-self._eraser_width,
                                                           event.y-self._eraser_width,
                                                           event.x+self._eraser_width,
                                                           event.y+self._eraser_width)
            if len(shapesInCanvas) > 0:
                for figure in shapesInCanvas:
                    if not figure in self._shapesById:
                        continue
                    shape2delete = self._shapesById[figure]
                    del self._shapesById[figure]
                    shape2delete.delete()
            
            self._eraser = self._canvas.create_rectangle(event.x-self._eraser_width,
                                                        event.y-self._eraser_width,
                                                        event.x+self._eraser_width,
                                                        event.y+self._eraser_width, outline="grey")
            return
        
        if self._currentAction == "select":
            # perform move only if mouse event in selected figures
            if not self.isEventInSelected(event):
                return

            deltaX = event.x - self._startMouseEvent.x
            deltaY = event.y - self._startMouseEvent.y

            self._startMouseEvent.x += deltaX
            self._startMouseEvent.y += deltaY
            
            for shape in self._shapesById.values():
                if shape._selected:
                    shape._start._x += deltaX
                    shape._start._y += deltaY

                    shape._end = Point(shape._end._x + deltaX,  shape._end._y + deltaY)
                    
                    for i in range(0, len(shape._points), 2):
                        shape._points[i] = shape._points[i] + deltaX
                        shape._points[i+1] =  shape._points[i+1] + deltaY
                    
                    self._canvas.move(shape._figure, deltaX, deltaY)
                    self._canvas.move(shape._selection, deltaX, deltaY)

            return
    
        if self._currentAction in self._actions:
            return
        
        if self._currentShape != None:
           if self._current_tool == "text":
               return # text doesnot need drag
           if self._currentShape.drawType() != MULTI_POINT:
                # basic figures like rectangle or circle created while dragging the mouse
                self._currentShape.drawDuringMouseDrag(Point(event.x, event.y))


    def findByPoint(self, event):
        # returns list of figures
        # first, it search under mouse point
        # if nothing, search for figures that enclose mouse point
        x = event.x
        y = event.y

        shapesInCanvas = self._canvas.find_overlapping(event.x-3,event.y-3,event.x+3,event.y+3)
        if len(shapesInCanvas) == 0:
            all = self._canvas.find_all()

            res = []
            for shape in all:
                (x1,y1,x2,y2) = self._canvas.bbox(shape)

                if x >= x1 and x <= x2 and y >= y1 and y <= y2:
                    res.append(shape)
            return res
        else:
            return shapesInCanvas
        
    def unselectAll(self):
        for shape in self._shapesById.values():
            if shape == None:
                continue

            shape.unselect()

    def mouseReleased(self, event):
        # when erasing, its possible to remove figure just by click
        if self._currentAction == "erase":
            if self._eraser != None:
                self._canvas.delete(self._eraser)
            shapesInCanvas = self._canvas.find_overlapping(event.x-5,event.y-5,event.x+5,event.y+5)
            if len(shapesInCanvas) == 0:
                return
            
            for s in shapesInCanvas:
                if s in self._shapesById:
                    ourShape = self._shapesById[s]
                    del self._shapesById[s]
                    ourShape.delete()
                    break
                else:
                    pass

        if self._currentAction == "select":
            shapesInCanvas = self.findByPoint(event)
            if len(shapesInCanvas) == 0:
                self.unselectAll()
                return
            else:
                pass

            firstShapeInSelection = shapesInCanvas[len(shapesInCanvas)-1]
            if firstShapeInSelection in self._shapesById:
                ourShape = self._shapesById[firstShapeInSelection]

                if self._shiftPressed == False:
                    # unselect all before selection on clicked fugure
                    self.unselectAll()

                if ourShape._selected:
                    pass
                else:
                    ourShape.select()
                    
                    if self._shiftPressed == False:
                    # update properties: color and width only if one selected
                        if self._pen_color != ourShape._color:
                            self._pen_color = ourShape._color
                            self.change_pen_color_only(ourShape._color)

                        if self._pen_width != ourShape._width:
                            if not ourShape.hasFont():
                                self._pen_width = ourShape._width
                                self.change_pen_width_only(ourShape._width)

                        if ourShape.hasFont():
                            if self._font_family != ourShape._font_family:
                                self._font_family = ourShape._font_family
                                self._font_var.set(ourShape._font_family)
                            
                            if self._font_size != ourShape._font_size:
                                self._font_size = ourShape._font_size
                                self._font_size_var.set(ourShape._font_size)
                            
                            
            else:
                pass

            return

        if self._currentAction in self._actions:
            return
        
        if self._currentShape != None and self._currentShape.drawType() == MULTI_POINT:
            return
        
        if self._currentShape == None:
            return
        if self._currentShape.drawType() == MULTI_POINT:
            return
        
        if self._current_tool == "text":
            entry:tki.Entry = self._currentShape.createEntryWidget()
            entry.bind("<Return>", self.finishtextCreation)
            return # Text still need some input
        
        newShapeFigure = self._currentShape.draw(Point(event.x, event.y))
        self._shapesById[newShapeFigure] = self._currentShape
        self._currentShape = None

    def finishtextCreation(self, event):
        # text creation done in 2 steps;
        # first user picks a point on the canvas
        # and sees input widget for text
        # after he enters text and presses enter or clicks on canvas,
        # text figure finalized
        self._currentShape._text = self._currentShape._widget.get()
        self._currentShape._canvas.delete(self._currentShape._entry_widget)
        self._currentShape._entry_widget = None

        newShapeFigure = self._currentShape.draw(Point(self._currentShape._start._x,
                                                        self._currentShape._start._y))

        # text figure does not have end point, so use bbox function
        # to calculate it
        (x1,y1,x2,y2) = self._canvas.bbox(newShapeFigure)

        self._currentShape._start = Point(x1,y1)
        self._currentShape._end = Point(x2,y2)
        self._shapesById[newShapeFigure] = self._currentShape
        self._currentShape = None

    def change_pen_color(self,color):
        self._pen_color = color
        btn:tki.Button = self._colors[color]
        btn.focus_set()
        if self._currentShape != None:
            self._currentShape._color = self._pen_color
        
        for s in self.getSelectedShapes():
            s.setColor(self._pen_color)

        self._colors_frame.config(foreground=self._pen_color)

    def change_pen_color_only(self,color):
        self._pen_color = color
        btn:tki.Button = self._colors[color]
        btn.focus_set()
        self._colors_frame.config(foreground=self._pen_color)

    def change_pen_width_only(self, width):
        self._pen_width = width
        self._slider.set(self._pen_width)
        
    def draw_shape_with_selection(self, shape:BasicShape):
        f = shape.draw_with_selection()
        shape._figure = f
        self._shapesById[f] = shape
        

    def change_pen_width(self,width):
        self._pen_width = int(width)

        for s in self.getSelectedShapes():
            s.setWidth(self._pen_width)

    def change_eraser_size(self,size):
        self._eraser_width = int(size)

    def start(self):
        self._root.mainloop()

    def export_file(self):
        filename = fd.asksaveasfilename(defaultextension=".jpeg", filetypes=(("JPEG", "*.jpeg"),))
        if filename == '':
            return
        
        (x1,y1,x2,y2) = self._canvas.bbox("all")
        img = Image.new("RGB", (x2-x1, y2-y1), color="white") 
  
        # # create rectangle image 
        for s in self._shapesById.values():
            s.rawDraw(img,x1,y1)

        img.save(filename)

    def save_file_on_controls(self, e):
        self.save_file()

    def save_file(self):
        if self._file_name == '':
            filename = fd.asksaveasfilename()
            if filename == '':
                return
            self._file_name = filename

        self._root.title(self._file_name)
        all_shapes = []
        for s in self._shapesById.values():
            all_shapes.append(s)

        with open(self._file_name, 'wb') as f:
            pickle.dump(all_shapes, f)

    def load_file(self):
        filename = fd.askopenfilename()
        if filename == '':
            return
        
        self.change_action("reset")
        all_shapes = self._shapesById.values()
        file = open(filename, 'rb') 
        all_shapes = pickle.load(file)
        for s in all_shapes:
            s._canvas = self._canvas
            s._figure = None
            f = s.redraw()
            self._shapesById[f] = s

        self._file_name = filename
        self._root.title(self._file_name)

