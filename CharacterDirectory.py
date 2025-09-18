from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

from Character import userCharacters

from Tab import Tab

from CharacterPage import CharacterPage


class CharacterDirectory(Tab):
  def __init__(self, coreTabWidget, title="Character Sheets"):
    super().__init__(coreTabWidget, title)

    # Build the tabber that will hold all the tabs
      
    self.layout = QVBoxLayout()
    self.setLayout(self.layout)
    self.characterSheetTabWidget = QTabWidget()
    self.layout.addWidget(self.characterSheetTabWidget) 

    # Each run-thru of this loop makes a new tab for each character. This is the meat of the page!
    if len(userCharacters) == 0:
      widget=QLabel("""No characters found. You can create a new character with the New Character tab. 
                    \n\nAlternately, you can import your characters from an older version. \nTo do so, navigate into the Characters folder of your previous version and \ncopy and paste characters.pkl into this version's Characters folder. \nI try to keep backwards compatibility but it's not guaranteed, so this may or may not work.""")
      self.layout.addWidget(widget)
      self.layout.addStretch()
    else:
      for character in userCharacters:
        CharacterPage(self.characterSheetTabWidget, character, title=character.name)
        #Tab(self.characterSheetTabWidget, character.name).createNewCharTab(character)

    self.updateCharacterTabs()


        