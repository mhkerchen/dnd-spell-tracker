
# You can pry import * from my cold, dead hands. 
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

TRUNCATE_LENGTH = 400
TRUNCATE_MAX_LENGTH = 600 # should be a bit above TRUNCATE_LENGTH. Prevents situations where you press "See more" to add like 3 characters.

class MidsizeSpellPaneEntry(QWidget):
   def __init__(self, spell,cantripClass=None):
      super().__init__()
      self.forceHide = False

      
      self.setStyleSheet("background-color: gainsboro;")
      self.setAutoFillBackground(True)
      self.setAttribute(Qt.WA_StyledBackground, True)

      #self.setFixedWidth(1500)

      self.spellObj = spell
    
      layout = QVBoxLayout() # Holds all the everything :)
      self.setLayout(layout)
      
      headerLayout = QHBoxLayout() # Holds the name and school of magic. 
      layout.addLayout(headerLayout)  # Display it
      
      headerLayout.setContentsMargins(0,0,0,0) # Removes the unsightly extra gapping that otherwise occurs around the name and school
      
      # The name of the spell
      widget = QLabel("<b>"+spell.name+"</b>")
      widget.setSizePolicy(QSizePolicy.Fixed,QSizePolicy.Fixed) # Makes the two labels be right next to each other
      headerLayout.addWidget(widget)
      
      headerLayout.addItem(QSpacerItem(5,5))  # Add a small spacer
      
      # The school of the spell, in gray
      if (spell.level == 0):
        if cantripClass == "MonoClass": # No label necessary + we're on the Cantrips page
          widget = QLabel(" <i>cantrip</i>")
          widget.setStyleSheet("color: gray;") 

        elif cantripClass != None: # We're on the Cantrips page but a label is necessary
          widget = QLabel(" <i>cantrip from "+cantripClass+"</i>")
          widget.setStyleSheet("color: gray;") 
        else:
          widget = QLabel(" [cantrip]")

      else:
        widget = QLabel(" [level "+str(spell.level)+"]")
      headerLayout.addWidget(widget)
      widget.setSizePolicy(QSizePolicy.Maximum,QSizePolicy.Fixed) # Makes the two labels be right next to each other

      headerLayout.addItem(QSpacerItem(15,5))  # Add a small spacer

      # Build up the miscellaneous tags.
      additionalTags = []
      if (spell.ritual=="True"):
        additionalTags.append("Ritual")
      if (spell.isConcentration):
        additionalTags.append("Concentration")
      if (spell.hasValuedComponent):
        additionalTags.append("Specific Component")
        
      if (additionalTags != []):
        widget = QLabel("<i>"+", ".join(additionalTags)+"</i>")
        headerLayout.addWidget(widget)
        widget.setSizePolicy(QSizePolicy.Maximum,QSizePolicy.Fixed) # Makes the two labels be right next to each other
        widget.setStyleSheet("color: gray;")


      headerLayout.addStretch()


      # Add the bar of basic information, including level and casting info


      self.truncateState = "n/a"


      descText = spell.desc
      # if "\n" in descText:
      #   descText = spell.desc.split("\n")[0]
      if len(descText) > TRUNCATE_MAX_LENGTH:
         self.descbox = QLabel(descText[:TRUNCATE_LENGTH].strip())
         self.descbox.setText(self.descbox.text() +"...")
         self.truncateState = "truncated"
      else:
        self.descbox = QLabel(descText.strip())
         
      self.descbox.setWordWrap(True)

      
      layout.addWidget(self.descbox)

      if self.truncateState != "n/a":
        self.expandButton = QPushButton("more")
        self.expandButton.clicked.connect(self.changeTruncation)
        layout.addWidget(self.expandButton)


   def changeTruncation(self):
     if self.truncateState == "truncated":
       self.truncateState = "full"
       self.expandButton.setText("less")
       self.descbox.setText(self.spellObj.desc)
     else:
       self.truncateState = "truncated"
       self.expandButton.setText("more")
       self.descbox.setText(self.spellObj.desc[:TRUNCATE_LENGTH].strip() +"...")