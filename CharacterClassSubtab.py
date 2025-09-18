from PreparationSubtab import PreparationSubtab

from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

from PushButtonWithData import *

from Tab import Tab

from Spell import allSpellsDict

from MidsizeSpellPaneEntry import MidsizeSpellPaneEntry

from Character import getSlotsClassname

class CharacterClassSubtab(Tab):
  def __init__(self, coreTabWidget, className, character,title=None,type=None):
    self.className = className  
    '''NOTE: ^ This must be called before super() because when the core Tab class is initialized, 
      that's the part that adds the Tab to the TabWidget. This in turn triggers the currentChanged
      hook, which triggers updateSpellcastingModifiers, which requires className to be initialized. 
    '''
    super().__init__(coreTabWidget, title)

    self.character = character
    self.type = type
    self.title = title

    self.layout = QVBoxLayout()
    self.setLayout(self.layout)
    self.character = character 

    # Make all the tabs :)
    #self.character.allClassTabs[key+"Widget"] = preparedSpellsLayout
    #if "maxPrepared" in self.character.spellListDetails[className]:
    # TODO: these should be updated whenever you edit the character page
    self.preparedLabel = QLabel("--")
    self.prepareButton = None
    self.setPreparedCount()

    self.layout.addWidget(self.preparedLabel)
    self.prepareButton.clicked.connect(self.openPreparePane)
    self.layout.addWidget(self.prepareButton)


    self.preparedSpellScrollbox = QScrollArea()
    self.preparedSpellScrollbox.setWidgetResizable(True)
    self.layout.addWidget(self.preparedSpellScrollbox)

  def setPreparedCount(self):
    if self.type == "Prepared":
      self.preparedLabel.setText("Max prepared: "+str(self.character.spellListDetails[self.className]["maxPrepared"]))
      self.prepareButton = PushButtonWithData("Prepare Spells", {"character":self.character, "className":self.className, "mode":self.type})
    #elif "maxKnown" in self.character.spellListDetails[className]:
    if self.type == "Known":
      self.preparedLabel.setText("Max spells known: "+str(self.character.spellListDetails[self.className]["maxKnown"]))
      self.prepareButton = PushButtonWithData("Edit ", {"character":self.character, "className":self.className, "mode":self.type})
    #else:
    if self.type == "Spellbook":
      self.preparedLabel.setText("Spells in spellbook: "+str(len(self.character.spellLists[self.className]["Spellbook"])))
      self.prepareButton = PushButtonWithData("Edit Spellbook", {"character":self.character, "className":self.className, "mode":self.type})
    
    if self.type == "Cantrips":
      totalCantrips = 0
      self.preparedLabel.setText("Cantrips known: ")
      stringsTemp = []
      for classname in self.character.castersPlusLevels:
        classCantrips = getSlotsClassname(classname, self.character.castersPlusLevels[classname], 0)
        totalCantrips += classCantrips
        stringsTemp.append(str(classCantrips) + " from "+classname)
      self.preparedLabel.setText(self.preparedLabel.text()+", ".join(stringsTemp))
      self.preparedLabel.setText(self.preparedLabel.text()+' ('+str(totalCantrips)+" total)")
      self.prepareButton = PushButtonWithData("Change Cantrips", {"character":self.character, "className":self.className, "mode":self.type})
    

      
  def openPreparePane(self):
    sender = self.sender()
    character = sender.data["character"]
    className = sender.data["className"]
    mode = sender.data["mode"]

    tagline = "N?A"
    if mode=="Known":
      tagline = "Edit known spells"
    elif mode=="Prepared":
      tagline = "Change prepared spells"
    elif mode=="Spellbook":
      tagline = "Edit spellbook"
    elif mode=="Cantrips":
      tagline = "Change cantrips"

    if mode=="Cantrips":
      PreparationSubtab(
        self.tabWidget, 
        tagline, 
        character, 
        className, 
        mode,
        self.title)
    else:
      PreparationSubtab(
        self.tabWidget, 
        tagline+" ["+className+" "+str(character.castersPlusLevels[className])+"]", 
        character, 
        className, 
        mode,
        self.title)


    self.tabWidget.setCurrentIndex(self.tabWidget.count()-1)

  def refresh(self):
    self.setPreparedCount()


    preparedSpellsLayout = QVBoxLayout()
    #preparedSpellsLayout.setSizeConstraint(QLayout.SetFixedSize) # Prevents the widgets inside the layout from getting "squished"

    w = QWidget() # The widget, containing the layout we're gonna build, that preparedSpellsLayout scrolls over
    w.setLayout(preparedSpellsLayout)

    # Creates each label and adds it to the layout

    if self.type != "Cantrips":
      for spell in self.character.spellLists[self.className][self.type]:
        preparedSpellsLayout.addWidget(MidsizeSpellPaneEntry(allSpellsDict[spell]))

    else:
      # Cantrip-special code
      for classOpt in self.character.castersPlusLevels:

        for spell in self.character.spellLists[classOpt]["Cantrips"]:

          if len(self.character.castersPlusLevels) > 1:

            preparedSpellsLayout.addWidget(MidsizeSpellPaneEntry(allSpellsDict[spell], cantripClass=classOpt))

          else: # If you only have one class, then it doesn't display the class that granted your cantrip

            preparedSpellsLayout.addWidget(MidsizeSpellPaneEntry(allSpellsDict[spell], cantripClass="MonoClass"))



    preparedSpellsLayout.addStretch() # Makes the list of spells top-aligned

    self.preparedSpellScrollbox.setWidget(w)  # Adds the layout (via a widget) to be displayed