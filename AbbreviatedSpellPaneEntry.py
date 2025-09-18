
# You can pry import * from my cold, dead hands. 
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

from Character import getSlotsClassname

from Constants import CLASSNAMES

from Spell import allSpellsDict

class AbbreviatedSpellPaneEntry(QWidget):
   def __init__(self, spell, className, character, mode, parent, isCantrip=False):
      super().__init__()

      
      self.setStyleSheet("background-color: gainsboro;")
      self.setAutoFillBackground(True)
      self.setAttribute(Qt.WA_StyledBackground, True)

      #self.setFixedWidth(1500)

      self.spellObj = spell

      self.character = character 
      self.className = className
      self.mode = mode
      self.parent = parent

      self.forceHide = False

      vertlay = QVBoxLayout()
    
      self.layout = QHBoxLayout() # Holds all the everything :)
      self.setLayout(vertlay)

      vertlay.addLayout(self.layout)


      # The name of the spell
      widget = QLabel("<b>"+spell.name+"</b>")
      #widget.setSizePolicy(QSizePolicy.Fixed,QSizePolicy.Fixed) # Makes the two labels be right next to each other
      self.layout.addWidget(widget)
      
      self.layout.addItem(QSpacerItem(5,5))  # Add a small spacer
      
      # The school of the spell, in gray
      if (spell.level == 0):
        widget = QLabel(" [cantrip]")
      else:
        widget = QLabel(" [level "+str(spell.level)+"]")
      self.layout.addWidget(widget)
      #widget.setSizePolicy(QSizePolicy.Maximum,QSizePolicy.Fixed) # Makes the two labels be right next to each other

      self.layout.addItem(QSpacerItem(5,5))  # Add a small spacer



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
        self.layout.addWidget(widget)
        #widget.setSizePolicy(QSizePolicy.Maximum,QSizePolicy.Fixed) # Makes the two labels be right next to each other
        widget.setStyleSheet("color: gray;")


      #headerLayout.addStretch()


      self.layout.addStretch() # Add a small spacer
      # Add the bar of basic information, including level and casting info

      descText = spell.desc
      if "\n" in descText:
        descText = spell.desc.split("\n")[0]
      descbox = QLabel(descText[:300].strip())
      if len(descText) > 300:
         descbox.setText(descbox.text() +"...")
      descbox.setWordWrap(True)
      descbox.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Maximum)

      
      vertlay.addWidget(descbox)
      self.cantripCheckboxes = {}
    
      self.cantripPrepLayout = QHBoxLayout()
      
      if mode=="Cantrips":  # No need to generate cantrip checkboxes for normal spells

          for key in character.castersPlusLevels:
            if character.castersPlusLevels[key] > 0:
              w = QCheckBox("Learn cantrip ("+key+")")
              if key in spell.valid_casters:
                pass
              else:
                w.hide()  # TODO: this should be updated when filters update, too!
              w.clicked.connect(self.onClick)
              self.cantripCheckboxes[key] = w
              self.cantripPrepLayout.addWidget(w)

      vertlay.addLayout(self.cantripPrepLayout)


      #self.layout.setContentsMargins(0,0,0,0) # Removes the unsightly extra gapping that otherwise occurs around the name and school
      text="N?A"
      if mode=="Prepared":
        text = "Prepare"
      elif mode=="Known":
        text = "Learn"
      elif mode=="Spellbook":
        text = "Include in book"

      w = QCheckBox(text)
      w.clicked.connect(self.onClick)
      self.cantripCheckboxes["Universal"] = w
      self.cantripPrepLayout.addWidget(w)
      self.cantripPrepLayout.addStretch()
      if mode=="Cantrips":
        w.hide()

      #self.layout.addStretch()


   # Unchecks the proper checkbox (i.e. when a spell is removed from the pane)
   def uncheckForClassFromPane(self, data):
      if data not in CLASSNAMES:
        data = "Universal"
        
      self.cantripCheckboxes[data].setChecked(False)

   # Shows all cantrip checkboxes (ie not Universal)
   def showAllCheckboxesCantrip(self):
     for checkboxKey in self.cantripCheckboxes:
       if checkboxKey != "Universal":
         self.cantripCheckboxes[checkboxKey].show()
         
   def hideAllCheckboxesCantrip(self):
     for checkboxKey in self.cantripCheckboxes:
       if checkboxKey != "Universal":
        w = self.cantripCheckboxes[checkboxKey]
        if checkboxKey in self.spellObj.valid_casters:
          w.show()
        else:
          w.hide()


   def checkForClassFromPane(self, data):
      if data not in CLASSNAMES:
        data = "Universal"
        
      self.cantripCheckboxes[data].setChecked(True)


   def uncheckAll(self):
     for entry in self.cantripCheckboxes:
       self.cantripCheckboxes[entry].setChecked(False)

   def onClick(self):
    # Get what class box was toggled
    curBox = self.sender()
    senderClass = "NA"
    for className in self.cantripCheckboxes:
      if self.cantripCheckboxes[className] == curBox:
        senderClass = className
        break

    if curBox.isChecked():
      
      # Check that you *can* prepare it
      if self.atMax(classForCantrips=senderClass):
        # Can't prep it -- uncheck the box!
        curBox.setChecked(False)
        return
      else:
        # Prep OK
        if className == "Universal":
          self.parent.addToChosenSpells(self.spellObj.level, self.spellObj.slug)
        else:
          self.parent.addToChosenSpells(className, self.spellObj.slug)

    else:
      # must be removed from chosen spells
      if className == "Universal":
        self.parent.removeFromChosenSpells(self.spellObj.level, self.spellObj.slug)
      else:
        self.parent.removeFromChosenSpells(className, self.spellObj.slug)


   def atMax(self, classForCantrips=None):

    if self.parent.isIgnoringCap:
      return False
    # Check to see if we've met the max amount of prepared spells
    if self.mode != "Cantrips":
      maxCount = self.character.spellListDetails[self.className]["max"+self.mode]
    else:
      maxCount = self.character.spellListDetails[classForCantrips]["Cantrips"]

    currentCount = 0
    if self.mode != "Cantrips":
      currentCount = len(self.parent.chosenSpells)

    else:
      for dictentry in self.parent.chosenSpells:
        if dictentry['info']==classForCantrips:
          currentCount += 1

    print(maxCount)
    print(currentCount)
    if maxCount <= currentCount:
      return True
    else:
      return False