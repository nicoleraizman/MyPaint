import tkinter as tki
import typing

class Point:
    _x = 0
    _y = 0

    def __init__(self,x:int,y:int):
        self._x = x
        self._y = y

    def __str__(self) -> str:
        return (str(self._x)+","+str(self._y))

        


