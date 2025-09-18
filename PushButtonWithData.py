

from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *


class PushButtonWithData(QPushButton):
   def __init__(self, text, data):
      super().__init__(text)
      self.data = data

