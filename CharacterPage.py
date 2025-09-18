# Houses all of the tabs with characters. This one's a chonker.
# TODO: break down further, with a CharacterPage


from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

from PushButtonWithData import *
from CharacterClassSubtab import CharacterClassSubtab

from Tab import Tab

from EditCharacterPage import EditCharacterPage


class CharacterPage(Tab):
  def __init__(self, coreTabWidget, character, title="Untitled"):
    super().__init__(coreTabWidget, title)
    self.character = character

    # This holds everything below the name -- the header and the classes TabWidget directly.
    # Set it up as a VBox so we can put the header in the right place. 
    self.layout = QVBoxLayout()
    self.setLayout(self.layout)
    # Holds all the spell slot data. 
    # Initialize and add to the display.
    headerLayout = QHBoxLayout()
    self.layout.addLayout(headerLayout)

    self.spellSlotUIItems = []  # 99% sure this isn't needed. But the 1% of doubt keeps me up at night

    # Create the spell slot widgets -- one set per character
    for slot in self.character.maxSlots: 
      if slot != 0:   # skip cantrips
        # Initialize the layout
        spellSlotLayout = QVBoxLayout()
        spellSlotLayout.setSpacing(0)
        spellSlotWidget = QWidget()
        spellSlotWidget.setLayout(spellSlotLayout)
        headerLayout.addWidget(spellSlotWidget)  # Stick this slot into the header
        self.spellSlotUIItems.append(spellSlotLayout)  # Save this layout in the CharacterUI object for accessing later
        
        spellSlotWidget.setFixedSize(175,250)
        
        # Initialize the labels and buttons
        slotsLabel = QLabel("Level "+str(slot))
        slotsLabel.setAlignment(Qt.AlignCenter)
        spellSlotLayout.addWidget(slotsLabel)
              
        slotsNumber = QLabel("#/#+\n\n")  # this gets set in updateSlotsDisplay
        slotsNumber.setAlignment(Qt.AlignCenter)
        spellSlotLayout.addWidget(slotsNumber)
        
        widget = PushButtonWithData("Spend", {"slot":slot, "character":self.character})
        spellSlotLayout.addWidget(widget)
        widget.clicked.connect(self.onClickSlotSpend)

        widget = PushButtonWithData("Recover", {"slot":slot, "character":self.character})
        spellSlotLayout.addWidget(widget)
        widget.clicked.connect(self.onClickSlotRecover)

    headerLayout.addStretch()

    # add Spellcasting Bonuses skeleton
    self.castingModifierLayout = QVBoxLayout()
    castingWidget = QWidget()
    castingWidget.setFixedSize(250,250)
    castingWidget.setLayout(self.castingModifierLayout)
    headerLayout.addWidget(castingWidget)

    # Fill out the spellcasting widgets (they'll be filled on updateSpellcastingModifiers)
    self.castingModifierLayout.addWidget(QLabel("Casting Lvl: "))
    self.castingModifierLayout.addWidget(QLabel("Spell Mod: "))
    self.castingModifierLayout.addWidget(QLabel("Atk: +"))
    self.castingModifierLayout.addWidget(QLabel("DC: "))

    # Recover all spell slots button
    self.recoverSlotsButton = QPushButton("Recover all slots")
    self.recoverSlotsButton.clicked.connect(self.onClickRecoverAllSlots)  # Hook to recovery function
    self.layout.addWidget(self.recoverSlotsButton)
    self.character.recoverAllSlots()

    # Now let's make the tab widget that holds the classes!
    # Put it on the layout, then hook up the code that makes sure that the spellcasting modifiers update correctly. 
    self.widgetHoldingClasses = QTabWidget(self)
    self.layout.addWidget(self.widgetHoldingClasses)

    self.widgetHoldingClasses.currentChanged.connect(self.updateSpellcastingModifiers)

    

    self.editCharButton = QPushButton("Edit "+self.character.name)
    self.editCharButton.clicked.connect(self.popupEditCharacter)  # Hook to recovery function
    self.layout.addWidget(self.editCharButton)
    self.editCharButton.setFixedWidth(500)

    # Each class gets its own tab, and two sub classes. And then NO MORE TABS!!
    hasUpdated = False # really kludgey solution to a graphical interface glitch 
    
    # Add the cantrip tab
    CharacterClassSubtab(self.widgetHoldingClasses, "Cantrips", character, title="Cantrips", type="Cantrips")


    for className in self.character.castersPlusLevels:
      # Update the casting modifiers (remeber those? They're stored in the character tab)
      if not hasUpdated:
        self.updateSpellcastingModifiers()
        # self.castingModifierLayout.itemAt(0).widget().setText("Casting Lvl: "+str(self.character.castersPlusLevels[className]))
        # self.castingModifierLayout.itemAt(1).widget().setText("Spell Mod: "+str(self.character.castersPlusAttr[className]))
        # self.castingModifierLayout.itemAt(2).widget().setText("Atk: +"+str(self.character.castersPlusAttr[className] + self.character.proficiency))
        # self.castingModifierLayout.itemAt(3).widget().setText("DC: "+str(self.character.castersPlusAttr[className] + self.character.proficiency + 8))
        self.updateSlotsDisplay()
        hasUpdated = True
        
      # Make the tab for this class.
      for page in self.character.spellLists[className]:
        if page != "Cantrips":
          CharacterClassSubtab(self.widgetHoldingClasses, className, character, title=page+" ("+className+")", type=page)
      



 
      

  def popupEditCharacter(self):
    sender = self.sender()
    character = self.character

    # Remember we need to retreat up a level!
    #Tab(self.getParentTabWidget(), 'Edit "'+character.name+'"').createNewOrEditCharPage(character)
    EditCharacterPage(self.getParentTabWidget(), character)

    self.getParentTab().switchToTab('Edit "'+character.name+'"')




  def onClickSlotSpend(self):
    
    senderButton = self.sender()
    level = senderButton.data["slot"]
    character = senderButton.data["character"]
    if character.currentSlots[level] > 0:
      character.currentSlots[level] -= 1

    self.updateSlotsDisplay()

  def onClickSlotRecover(self):
    
    senderButton = self.sender()
    level = senderButton.data["slot"]
    character = senderButton.data["character"]
    if character.currentSlots[level] < character.maxSlots[level]:
      character.currentSlots[level] += 1


    self.updateSlotsDisplay()

  def onClickRecoverAllSlots(self):
    self.character.recoverAllSlots()

    self.updateSlotsDisplay()


  # TODO: Currently, this takes advantage of the fact that both a PrepareSubtab and a CharacterClassSubtab
  # coincidentally both use className to store the name of the class that the modifiers should display for. 
  # I should change the structure such that either a) this function handles a PrepareSubtab and a CharacterClassSubtab
  # differently or b) the two tabs relate to each other such that className is the same in the two of them.
  def updateSpellcastingModifiers(self):
    
    className = self.widgetHoldingClasses.currentWidget().className
    #className = self.widgetHoldingClasses.tabText(self.widgetHoldingClasses.currentIndex())
    if className == "Cantrips":

      # Cantrips are complex! 
      if len(self.character.castersPlusLevels) > 1:

        self.castingModifierLayout.itemAt(0).widget().setText("Multiclass Cantrip")
        self.castingModifierLayout.itemAt(1).widget().setText("WIS: "+str(self.character.wisdom))
        self.castingModifierLayout.itemAt(2).widget().setText("INT: "+str(self.character.wisdom))
        self.castingModifierLayout.itemAt(3).widget().setText("CHA: "+str(self.character.wisdom))

      else:

        for key in self.character.castersPlusLevels:

          self.castingModifierLayout.itemAt(0).widget().setText("Class Lvl: "+str(self.character.castersPlusLevels[key]))
          self.castingModifierLayout.itemAt(1).widget().setText("Spell Mod: "+str(self.character.castersPlusAttr[key]))
          self.castingModifierLayout.itemAt(2).widget().setText("Atk: +"+str(self.character.castersPlusAttr[key] + self.character.proficiency))
          self.castingModifierLayout.itemAt(3).widget().setText("DC: "+str(self.character.castersPlusAttr[key] + self.character.proficiency + 8))


    else:

      self.castingModifierLayout.itemAt(0).widget().setText("Casting Lvl: "+str(self.character.castersPlusLevels[className]))
      self.castingModifierLayout.itemAt(1).widget().setText("Spell Mod: "+str(self.character.castersPlusAttr[className]))
      self.castingModifierLayout.itemAt(2).widget().setText("Atk: +"+str(self.character.castersPlusAttr[className] + self.character.proficiency))
      self.castingModifierLayout.itemAt(3).widget().setText("DC: "+str(self.character.castersPlusAttr[className] + self.character.proficiency + 8))
  


  # Reflects the changes made when the character sheet is edited. Does not update preparation panes, but does create them
  def refreshCharacterSheet(self):
    # Update name of person in tab (e.g. Syrah), and also in the edit button ("Edit Syrah")
    self.editCharButton.setText("Edit "+self.character.name)
    self.renameTab(self.character.name)


    temp_createdTabs = []
    #for className in self.character.castersPlusLevels:

    # create the createdTabs list, and remove any classes that have since been deleted
    for index in range(self.widgetHoldingClasses.count()):
      className = self.widgetHoldingClasses.widget(index).className
      if className not in self.character.castersPlusLevels and not className=="Cantrips": # it's been deleted since, OR is the cantrip tab
        self.widgetHoldingClasses.removeTab(index)
      else:
        temp_createdTabs.append(className)

    # add any new tabs
    for className in self.character.castersPlusLevels:
      if className not in temp_createdTabs:
        # this class was newly added! we have to add it
        for page in self.character.spellLists[className]:
          CharacterClassSubtab(self.widgetHoldingClasses, className, self.character, title=page+" ("+className+")", type=page)
        
    # And then rename and repopulate the class tabs

    
    self.updateSlotsDisplay()  # Updates slots
    self.updateSpellcastingModifiers()  # Updates the modifier tab







  def updateSlotsDisplay(self):
    
    for slotLvl in range(1,10):
      slotWidget = self.spellSlotUIItems[slotLvl-1]  # reason for -1: there is no UI item for cantrips.
      if self.character.maxSlots[slotLvl] == 0:
        slotWidget.itemAt(0).widget().hide()
        slotWidget.itemAt(1).widget().hide()
        slotWidget.itemAt(2).widget().hide()
        slotWidget.itemAt(3).widget().hide()
      else:
        slotWidget.itemAt(0).widget().show()
        slotWidget.itemAt(1).widget().show()
        slotWidget.itemAt(2).widget().show()
        slotWidget.itemAt(3).widget().show()
        slotsNumber = slotWidget.itemAt(1).widget()
        slotsNumber.setText(
          str(self.character.currentSlots[slotLvl])+"/"+str(self.character.maxSlots[slotLvl]) +"\n"
          +("○"*(self.character.maxSlots[slotLvl]-self.character.currentSlots[slotLvl])) + ("●"*self.character.currentSlots[slotLvl])
          )#○ ●
        #
  
      
