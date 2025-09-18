
from Spell import allSpellsDict
from SpellPaneEntry import SpellPaneEntry

from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

from Tab import Tab


class SpellReferenceTab(Tab):
  def __init__(self, coreTabWidget):
    super().__init__(coreTabWidget, "Spell Reference")
  
    self.layout = QVBoxLayout()   
    self.setLayout(self.layout)

    # Create the search bar
    self.searchbar = QLineEdit()
    self.searchbar.setPlaceholderText("Type to filter shown spells")
    self.layout.addWidget(self.searchbar)
  
    # Create the filters layouts

    topFiltersLayout = QHBoxLayout()  # Always-shown filters

    self.layout.addLayout(topFiltersLayout) # Add filters to the tab/window

    # Add the always-shown filters 
    self.filter_level = self.createFilterListView(
        ["Cantrip", "level 1", "level 2", "level 3", "level 4", "level 5", "level 6", "level 7", "level 8", "level 9"], 
        topFiltersLayout, 250, 450)
    

    self.filter_valid_casters = self.createFilterListView(
        ["Bard", "Cleric", "Druid", "Paladin", "Ranger", "Sorcerer", "Warlock", "Wizard", "Artificer"], 
        topFiltersLayout, 250, 450)

    
    self.filter_misc = self.createFilterListView(
        ["Forbid ritual spells", "Show only ritual spells", "Forbid concentration spells", "Show only concentration spells", "Forbid spells w/ expensive components", "Show only spells w/ expensive components", "Forbid spells w/verbal component", "Forbid spells w/somatic component", "Forbid spells w/material components"], 
        topFiltersLayout, 600, 450, startSelected=False)
    
    self.filter_school = self.createFilterListView(
      ["Abjuration", "Conjuration", "Divination", "Enchantment", "Evocation", "Illusion", "Necromancy", "Transmutation"], 
        topFiltersLayout, 250, 450)

    self.filter_source = self.createFilterListView(
      ["Player's Handbook","Xanathar's Guide to Everything","Tasha's Cauldron of Everything","Fizban's Treasury of Dragons"], 
        topFiltersLayout, 500, 450)


    topFiltersLayout.addStretch()  # Spacing (fills in everything to the right)

    self.scrollbox_layout = QVBoxLayout()
    scrollWidget = QScrollArea()
    scrollWidget.setWidgetResizable(True)
    self.spellsContainer = QWidget()  # Contains the spells -- is the item that's scrolled over
    self.spellsContainer.setLayout(self.scrollbox_layout)  # Spells should be displayed in a VBox

    scrollWidget.setWidget(self.spellsContainer) # Put the spell container in the scroll view
    self.layout.addWidget(scrollWidget)  # Add the spell pane to the tab page
    
    # Generate a SpellPaneEntry from each spell
    for key in allSpellsDict:
      widget = SpellPaneEntry(allSpellsDict[key])
      #widget.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
      self.scrollbox_layout.addWidget(widget)

      
    self.scrollbox_layout.addStretch()

    self.label_shown_spells_count = QLabel("477 spells")
    self.layout.addWidget(self.label_shown_spells_count)  # Add the spell count to this page

    self.filterDict = {}
    self.onFilterUpdate() # make sure that the filter dict is established




    # Moved from line 28
    self.searchbar.textChanged.connect(self.updateSpellsShown)  # Update the view when you type
