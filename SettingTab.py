from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

from Tab import Tab

# WIP

class SettingTab(Tab):
  def __init__(self, coreTabWidget, title="Settings"):
    super().__init__(coreTabWidget, title)
    self.layout = QVBoxLayout()
    self.setLayout(self.layout)

    self.currentPalette = self.palette()

    self.previewObjects = {}

    self.currentPalette.setColor(QPalette.Base, QColor(7,7,77,128))
    self.currentPalette.setColor(QPalette.Window, QColor(7,7,77,128))
    self.currentPalette.setColor(QPalette.Button, QColor(7,7,77,128))

    #coreTabWidget.parent().setPalette(self.currentPalette)

    #coreTabWidget.setStyleSheet("QWidget {window-color: rgba(7,7,77,128);}")
    
    #coreTabWidget.setStyleSheet("QWidget {window-text: rgba(255,255,255,255);}")
    

    self.makeLabel("Window Color", self.currentPalette.Window)
    self.makeLabel("Window Text", self.currentPalette.WindowText)  # must be the same as .Text also
    self.makeLabel("Text Entry Background", self.currentPalette.Base)
    self.makeLabel("Button Color", self.currentPalette.Button)
    self.makeLabel("Button Text", self.currentPalette.ButtonText)
    self.makeLabel("Placeholder Text", self.currentPalette.PlaceholderText)
    self.makeLabel("Bright Text", self.currentPalette.BrightText)
    self.makeLabel("Highlight", self.currentPalette.Highlight)
    self.makeLabel("Highlighted Text", self.currentPalette.HighlightedText)

    self.layout.addStretch()
    
  def makeLabel(self, name, type):

    hbox = QHBoxLayout()
    w = QLabel(name)
    color = self.currentPalette.color(type)
    self.previewObjects[name] = w


    v = QLabel(" ")
    v.setStyleSheet("QWidget {background-color: rgba("+str(color.red())+", "+str(color.green()) +", "+str(color.blue())+", "+str(color.alpha())+ ");}")
    
    hbox.addWidget(v)
    hbox.addWidget(w)
    
    self.layout.addLayout(hbox)