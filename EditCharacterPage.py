from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

from Helpers import isInteger
from Character import userCharacters

from Tab import Tab


class EditCharacterPage(Tab):
  def __init__(self, coreTabWidget, character):
    super().__init__(coreTabWidget, 'Edit \"'+character.name+'"')
    
    if character==None:
      print("Error: no character given for EditCharacterPage")
    
    self.character = character 
    
    self.layout = QVBoxLayout()
    self.setLayout(self.layout)


    self.nameInput = QLineEdit()
    self.nameInput.setPlaceholderText(character.name)
    self.nameInput.setText(character.name)
    self.layout.addWidget(self.nameInput)

    # Set up the section where the user can choose the class(es) of their character
    self.classSelectionLayout = QHBoxLayout()
    self.layout.addLayout(self.classSelectionLayout)
    
    # Create labels
    self.classListWidget = QListWidget()
    self.classListWidget.setSelectionMode(QAbstractItemView.MultiSelection)
    self.classListWidget.setFixedSize(250,500)
    self.classListWidget.setSpacing(6)
    bank = ["Bard", "Cleric", "Druid", "Paladin", "Ranger", "Sorcerer", "Warlock", "Wizard", "Artificer"]
    self.classListWidget.addItems(bank)

    # If we're loading this from a character, you have to make sure the correct ones are selected.
    for itemIndex in range(len(bank)):
      curItemWidget = self.classListWidget.item(itemIndex)
      if curItemWidget.text() in character.castersPlusLevels:
        curItemWidget.setSelected(True)
      else:
        curItemWidget.setSelected(False)

    self.classListWidget.itemSelectionChanged.connect(self.onClassModified)
    self.classSelectionLayout.addWidget(self.classListWidget)

    # Create class level entry boxes

    classLevelInputLayout = QVBoxLayout()
    classLevelInputLayout.setSpacing(0)
    self.classSelectionLayout.addLayout(classLevelInputLayout)
    self.classSelectionLayout.addStretch()
    
    self.classLevelInputs = []
    for i in range(0, len(bank)):
      box = QLineEdit()
      box.setPlaceholderText(bank[i]+" level")
      box.setFixedWidth(200)
      box.textChanged.connect(self.onClassModified)
      classLevelInputLayout.addWidget(box)
      self.classLevelInputs.append(box)
    

    # Fill in the box values with the current values
    # Must be done after *all* boxes exist, or else it will error when it triggers
    # onClassModified
    for i in range(0, len(bank)):
      box = self.classLevelInputs[i]

      if bank[i] in character.castersPlusLevels:
        box.setText(str(character.castersPlusLevels[bank[i]]))
    
    self.onClassModified()
      

    # Add modifier edit boxes
    box = QLineEdit()
    box.setPlaceholderText("INT modifier")
    self.layout.addWidget(box)
    box.setFixedWidth(200)
    self.IntBox = box
    
    box = QLineEdit()
    box.setPlaceholderText("WIS modifier")
    self.layout.addWidget(box)
    box.setFixedWidth(200)
    self.WisBox = box
    
    box = QLineEdit()
    box.setPlaceholderText("CHA modifier")
    self.layout.addWidget(box)
    box.setFixedWidth(200)
    self.ChaBox = box

    self.IntBox.setText(str(character.intelligence))
    self.WisBox.setText(str(character.wisdom))
    self.ChaBox.setText(str(character.charisma))
      
    
    self.confirmButton = QPushButton("Confirm changes")
    self.layout.addWidget(self.confirmButton)
    self.confirmButton.clicked.connect(self.confirmChanges)


    self.characterPage_cancelButton = QPushButton("Cancel")
    self.characterPage_cancelButton.clicked.connect(self.cancelChanges)
    self.layout.addWidget(self.characterPage_cancelButton)

    # Display text if there's any data validation errors.
    self.validationMessageLabel = QLabel("")
    self.validationMessageLabel.setStyleSheet("color: red;")
    self.layout.addWidget(self.validationMessageLabel)

    
    self.characterPage_deleteButton = QPushButton("Delete "+character.name)
    self.characterPage_deleteButton.setStyleSheet("background-color: lightpink;")
    self.characterPage_deleteButton.clicked.connect(self.deleteCharacter)
    self.layout.addWidget(self.characterPage_deleteButton)


    self.layout.addStretch()

  # Cancels any changes made whilst editing.
  def cancelChanges(self):
    self.switchAndReturnToCharacterTab(self.nameInput.placeholderText())
    for index in range(self.tabWidget.count()):
      if self.tabWidget.tabText(index) == 'Edit "'+self.character.name+'"':
        self.tabWidget.removeTab(index)




  # Updates the visual layout of class selection when selected class is modified
  def onClassModified(self):
      for i in range(0, self.classListWidget.count()):
          currentWidget = self.classListWidget.item(i)
          if currentWidget.isSelected():
            self.classLevelInputs[i].setEnabled(True)
          else:
            self.classLevelInputs[i].setEnabled(False)

      

  # Saves changes to the character
  def confirmChanges(self):

    if self.areInputsValid():
      self.validationMessageLabel.setText("")

      classesWithLevels = {}
      for indexWidget in self.classListWidget.selectedItems():
        index = self.classListWidget.row(indexWidget)
        if self.classLevelInputs[index].text().isnumeric() and int(self.classLevelInputs[index].text()) !=0:
          classesWithLevels[indexWidget.text()] = int(self.classLevelInputs[index].text())

      self.character.updateInfo(
        self.nameInput.text(),
        classesWithLevels,
        int(self.IntBox.text()),
        int(self.WisBox.text()),
        int(self.ChaBox.text())
      )

      # Switch back to the tab of the character you just edited (with the old name!)
      characterTab = self.switchAndReturnToCharacterTab(self.nameInput.placeholderText())

      # Update the visuals incl. name
      characterTab.refreshCharacterSheet()

      # Delete this tab
      for index in range(self.tabWidget.count()):
        if self.tabWidget.tabText(index) == 'Edit "'+self.nameInput.placeholderText()+'"':
          self.tabWidget.removeTab(index)



  def areInputsValid(self):
    
    if self.nameInput.text() == "":
      self.validationMessageLabel.setText("Name must not be blank")
      return False
    elif not (isInteger(self.IntBox.text()) and isInteger(self.WisBox.text()) and isInteger(self.ChaBox.text())):
      self.validationMessageLabel.setText("All given attributes must be whole numbers")
      return False
    elif len(self.classListWidget.selectedItems()) == 0:
      self.validationMessageLabel.setText("Please select at least one spellcasting class")
      return False
    
    cumlvl = 0
    for indexWidget in self.classListWidget.selectedItems():
      index = self.classListWidget.row(indexWidget)
      if not self.classLevelInputs[index].text().isnumeric():
        self.validationMessageLabel.setText("Please ensure that all spellcasting classes have a class level given")
        return False
      else:
        cumlvl += int(self.classLevelInputs[index].text())
    
    if cumlvl > 20:
      self.validationMessageLabel.setText("Total level of character cannot exceed 20 ("+str(cumlvl)+")")
      return False


    return True


  # Returns and switches back to the character tab.
  def switchAndReturnToCharacterTab(self, characterName):
    characterTabWidget = None
    for index in range(self.tabWidget.count()): # Switch the view to character sheet view
      if self.tabWidget.tabText(index) == "Character Sheets":
        characterTabWidget = self.tabWidget.widget(index).characterSheetTabWidget
        self.tabWidget.setCurrentIndex(index)

    # Switches back to the proper character
    for index in range(characterTabWidget.count()):
      if characterTabWidget.tabText(index) == characterName:
        characterTabWidget.setCurrentIndex(index)
        return characterTabWidget.widget(index)


  # Deletes this character.
  # TODO: add a popup confirm box
  def deleteCharacter(self):
    
    deletedChar = self.character
    # Delete the original character page
    sheetsWidget = self.tabWidget.widget(2).characterSheetTabWidget
    chosenTab = None
    for tab in range(sheetsWidget.count()):
      curText = sheetsWidget.tabText(tab)
      curTab = sheetsWidget.widget(tab)
      if curText == deletedChar.name:
        chosenTab = curTab
        break
    sheetsWidget.removeTab(sheetsWidget.indexOf(chosenTab))
    chosenTab.deleteLater()
    chosenTab = None

    # Delete the character object
    userCharacters.remove(deletedChar)

    # Delete this tab
    self.switchToTab("Character Sheets")
    for index in range(self.tabWidget.count()):
      if self.tabWidget.tabText(index) == 'Edit "'+deletedChar.name+'"':
        self.tabWidget.removeTab(index)
