from Character import Character, userCharacters

from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

from Helpers import isInteger
from CharacterPage import CharacterPage

from Tab import Tab


class CreateCharacterPage(Tab):
  def __init__(self, coreTabWidget):
    super().__init__(coreTabWidget, "Create New Character")
    
    self.layout = QVBoxLayout()
    self.setLayout(self.layout)
      
    self.nameInput = QLineEdit()
    self.nameInput.setPlaceholderText("Character name")
    self.layout.addWidget(self.nameInput)


    self.classSelectionLayout = QHBoxLayout()
    self.layout.addLayout(self.classSelectionLayout)
    

    self.classListWidget = QListWidget()
    self.classListWidget.setSelectionMode(QAbstractItemView.MultiSelection)
    self.classListWidget.setFixedSize(250,500)
    self.classListWidget.setSpacing(6)
    bank = ["Bard", "Cleric", "Druid", "Paladin", "Ranger", "Sorcerer", "Warlock", "Wizard", "Artificer"]
    self.classListWidget.addItems(bank)
    self.classSelectionLayout.addWidget(self.classListWidget)

    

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
    
    
    self.onClassModified()
      
    self.classListWidget.itemSelectionChanged.connect(self.onClassModified)

    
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
      
    self.confirmButton = QPushButton("Create new character")
    self.layout.addWidget(self.confirmButton)
    self.confirmButton.clicked.connect(self.createNewCharClick)

    # Updates if there's any "!!!" errors.
    self.validationMessageLabel = QLabel("")
    self.validationMessageLabel.setStyleSheet("color: red;")
    self.layout.addWidget(self.validationMessageLabel)


    self.layout.addStretch()


  # Updates the visual layout of class selection when selected class is modified
  def onClassModified(self):
      for i in range(0, self.classListWidget.count()):
          currentWidget = self.classListWidget.item(i)
          if currentWidget.isSelected():
            self.classLevelInputs[i].setEnabled(True)
          else:
            self.classLevelInputs[i].setEnabled(False)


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
    
    for indexWidget in self.classListWidget.selectedItems():
      index = self.classListWidget.row(indexWidget)
      if not self.classLevelInputs[index].text().isnumeric():
        self.validationMessageLabel.setText("Please ensure that all spellcasting classes have a class level given")
        return False

    return True

  def createNewCharClick(self):

    if self.areInputsValid():
        self.validationMessageLabel.setText("")
        self.newCharacter()
        

  def newCharacter(self):

    castersPlusLevels = {}
    for indexWidget in self.classListWidget.selectedItems():
      index = self.classListWidget.row(indexWidget)
      if self.classLevelInputs[index].text().isnumeric() and int(self.classLevelInputs[index].text()) !=0:
        castersPlusLevels[indexWidget.text()] = int(self.classLevelInputs[index].text())


    newChar = Character(
        self.nameInput.text(),
        castersPlusLevels,
        int(self.IntBox.text()),
        int(self.WisBox.text()),
        int(self.ChaBox.text())
    )
    userCharacters.append(newChar)

    CharacterPage(self.getTab("Character Sheets").characterSheetTabWidget, newChar, title=newChar.name)

    self.switchToActiveCharacterTab(newChar.name)






  
  # Returns the newly created character tab, and switches to it too
  def switchToActiveCharacterTab(self, characterName):
    characterTabWidget = None
    for index in range(self.tabWidget.count()):
      if self.tabWidget.tabText(index) == "Character Sheets":
        characterTabWidget = self.tabWidget.widget(index).characterSheetTabWidget
        self.tabWidget.setCurrentIndex(index)

    for index in range(characterTabWidget.count()):
      if characterTabWidget.tabText(index) == characterName:
        characterTabWidget.setCurrentIndex(index)
        return characterTabWidget.widget(index)

