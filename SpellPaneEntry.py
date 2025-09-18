
# You can pry import * from my cold, dead hands. 
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *


class SpellPaneEntry(QWidget):
   def __init__(self, spell):
      super().__init__()

      self.spellObj = spell
      self.forceHide = False
    
      
      self.setStyleSheet("background-color: gainsboro;")
      self.setAutoFillBackground(True)
      self.setAttribute(Qt.WA_StyledBackground, True)

      layout = QVBoxLayout() # Holds all the everything :)
      self.setLayout(layout)
      
      headerLayout = QHBoxLayout() # Holds the name and school of magic. 
      layout.addLayout(headerLayout)  # Display it
      
      headerLayout.setContentsMargins(0,0,0,0) # Removes the unsightly extra gapping that otherwise occurs around the name and school
      
      # The name of the spell
      widget = QLabel(spell.name)
      widget.setSizePolicy(QSizePolicy.Fixed,QSizePolicy.Fixed) # Makes the two labels be right next to each other
      headerLayout.addWidget(widget)
      
      headerLayout.addItem(QSpacerItem(5,5))  # Add a small spacer
      
      # The school of the spell, in gray
      widget = QLabel(" <i>"+spell.school+"</i>")
      widget.setStyleSheet("color: gray;")
      headerLayout.addWidget(widget)


      # Add the bar of basic information, including level and casting info

      self.dataLayout = QHBoxLayout()
      layout.addLayout(self.dataLayout)  # Display it all

      if (spell.level == 0):
        self.makeDataLabel("Cantrip")
      else:
        self.makeDataLabel("Level "+str(spell.level))

      self.makeDataLabel("Casting time: <br/>"+spell.casting_time)
      self.makeDataLabel("Duration: <br/>"+spell.duration)
      self.makeDataLabel("Range: <br/>"+spell.cast_range)
      self.makeDataLabel("Components: <br/>"+", ".join(spell.components))

      # Build up the miscellaneous tags.
      additionalTags = ""
      if (spell.ritual=="True"):
        additionalTags = "<i>Ritual</i>"
      if (spell.isConcentration):
        additionalTags += "<br/><b>Concentration</b>"
      if (spell.hasValuedComponent):
        additionalTags += "<br/><i><b>Specific Component</b></i>"
        
      self.makeDataLabel(additionalTags)

      self.dataLayout.addStretch()

      descbox = QLabel(spell.desc)
      descbox.setWordWrap(True)

      layout.addWidget(descbox)

   # Inserts a new label into the data layout
   def makeDataLabel(self, label):
      widget = QLabel(label)
      widget.setFixedWidth(250)
      widget.setWordWrap(True)
      self.dataLayout.addWidget(widget)
    
