from Constants import CLASSNAMES

from Spell import allSpellsDict
from AbbreviatedSpellPaneEntry import AbbreviatedSpellPaneEntry

from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

from Tab import Tab

from Character import getSlotsClassname, saveCharacters

class PreparationSubtab(Tab):
  def __init__(self, tabWidget, title, character, className, mode, origTitle):
    super().__init__(tabWidget, title)

    self.tabTitle = title  # useful later on for deletion
    self.origTitle = origTitle  # useful for switching back to the original after preparation is terminated

    self.layout = QVBoxLayout()
    self.setLayout(self.layout)

    self.character = character
    self.className = className
    self.mode = mode

    # Create the search bar
    self.searchbar = QLineEdit()
    self.searchbar.setPlaceholderText("Type to filter shown spells")
    self.searchbar.textChanged.connect(self.updateSpellsShown)  # Update the view when you type
    self.layout.addWidget(self.searchbar)
  
    # Create the filters layouts
    allFiltersLayout = QHBoxLayout()  # Shows both filters

    # topFiltersLayout = QHBoxLayout()  # Always-shown filters

    # allFiltersLayout.addLayout(topFiltersLayout)

    self.layout.addLayout(allFiltersLayout) # Add filters to the tab/window

    # Add the always-shown filters 
    if className == "Cantrips":
      self.filter_level = self.createFilterListView(
          ["Cantrip", "level 1", "level 2", "level 3", "level 4", "level 5", "level 6", "level 7", "level 8", "level 9"], 
          allFiltersLayout, 250, 450, startSelected=False)
    else:
      self.filter_level = self.createFilterListView(
          ["Cantrip", "level 1", "level 2", "level 3", "level 4", "level 5", "level 6", "level 7", "level 8", "level 9"], 
          allFiltersLayout, 250, 450)
    

    self.filter_valid_casters = self.createFilterListView(
        ["Bard", "Cleric", "Druid", "Paladin", "Ranger", "Sorcerer", "Warlock", "Wizard", "Artificer"], 
        allFiltersLayout, 250, 450)

    
    self.filter_misc = self.createFilterListView(
        ["Forbid ritual spells", "Show only ritual spells", "Forbid concentration spells", "Show only concentration spells", "Forbid spells w/ expensive components", "Show only spells w/ expensive components", "Forbid spells w/verbal component", "Forbid spells w/somatic component", "Forbid spells w/material components"], 
        allFiltersLayout, 600, 450, startSelected=False)

    #topFiltersLayout.addStretch()  # Spacing (fills in everything to the right)


    # Create the advanced filters and slot them in
    self.filter_school = self.createFilterListView(
      ["Abjuration", "Conjuration", "Divination", "Enchantment", "Evocation", "Illusion", "Necromancy", "Transmutation"], 
        allFiltersLayout, 250, 450)

    self.filter_source = self.createFilterListView(
      ["Player's Handbook","Xanathar's Guide to Everything","Tasha's Cauldron of Everything","Fizban's Treasury of Dragons"], 
        allFiltersLayout, 500, 450)
    
    bonusFiltersLayout = QVBoxLayout()
    allFiltersLayout.addLayout(bonusFiltersLayout)

    if className == "Wizard" and mode == "Prepared":  # if classname in Character.spellbook_casters_list
      self.spellbookToggle = QCheckBox("Limit to spells in spellbook")
      bonusFiltersLayout.addWidget(self.spellbookToggle)
      self.spellbookToggle.clicked.connect(self.toggleSpellbookFilter)
      self.spellbookToggle.setChecked(True)

    if className == "Cantrips" and mode == "Cantrips":  # if classname in Character.spellbook_casters_list
      self.toggleRestrictByClass = QCheckBox("Ignore class restrictions")
      bonusFiltersLayout.addWidget(self.toggleRestrictByClass)
      self.toggleRestrictByClass.clicked.connect(self.doToggleClassRestriction)

    
    self.toggleIgnoreCap = QCheckBox("Ignore spell quantity caps")
    bonusFiltersLayout.addWidget(self.toggleIgnoreCap)
    self.toggleIgnoreCap.clicked.connect(self.doToggleIgnoreCap)
    self.isIgnoringCap = False

    bonusFiltersLayout.addStretch()



    allFiltersLayout.addStretch()

    #self.layout.addWidget(self.preparedSpellsCount)

    # Create the scrolling spell area
    self.scrollbox_layout = QVBoxLayout()
    scrollWidget = QScrollArea()
    scrollWidget.setWidgetResizable(True)
    self.spellsContainer = QWidget()  # Contains the spells -- is the item that's scrolled over
    self.spellsContainer.setLayout(self.scrollbox_layout)  # Spells should be displayed in a VBox

    scrollWidget.setWidget(self.spellsContainer) # Put the spell container in the scroll view
    #self.layout.addWidget(scrollWidget)  # Add the spell pane to the tab page
    
    # Generate a SpellPaneEntry from each spell
    self.spellEntryDict = {}
    for key in allSpellsDict:

      widget = AbbreviatedSpellPaneEntry(allSpellsDict[key], self.className, self.character, self.mode, self, isCantrip=(mode=="Cantrips"))


      if mode == "Cantrips":
        for cname in self.character.castersPlusLevels:
          if allSpellsDict[key].slug in self.character.spellLists[cname]["Cantrips"]:
            widget.checkForClassFromPane(cname)
      else:
        for cname in self.character.castersPlusLevels:
          if allSpellsDict[key].slug in self.character.spellLists[cname][mode]:
            widget.checkForClassFromPane("Universal")


      # else:
      #   if allSpellsDict[key].slug in self.character.spellLists[className][mode]:
      #     widget.addSpellToPreppedCantrip(cname)
        
      self.scrollbox_layout.addWidget(widget)
      self.spellEntryDict[allSpellsDict[key].slug] = widget

    # Shows a little pane of all the stuff that's prepared
    # TODO: has to be a little different for Cantrips

    self.preparationPaneLayout = QVBoxLayout()
    self.preparationPane = QListWidget()
    self.preparationPane.setFixedWidth(500)
    self.preparationPane.setSelectionMode(QAbstractItemView.NoSelection)

    # Create a display showing 
    self.preparedSpellsCount = QLabel("")
      #self.preparedSpellsCount = QLabel(str(len(self.character.spellLists[className][mode]))+"/"+str(character.spellListDetails[className]["max"+mode]))


    # The internal list of spells to add (slugs) plus the class of that spell
    self.initializeChosenSpells()
    self.updateSpellPane()
    self.preparationPane.sortItems()
    
    self.preparationPane.itemClicked.connect(self.unprepareSpell)


    self.clearAllButton = QPushButton("Clear all")

    self.clearAllButton.clicked.connect(self.clearAllPreparedSpells)


    self.preparationPaneLayout.addWidget(self.preparedSpellsCount)
    self.preparationPaneLayout.addWidget(self.clearAllButton)
    self.preparationPaneLayout.addWidget(self.preparationPane)



    self.both_layouts = QHBoxLayout()
    self.both_layouts.addWidget(scrollWidget)
    self.both_layouts.addLayout(self.preparationPaneLayout)

    self.layout.addLayout(self.both_layouts)

    self.label_shown_spells_count = QLabel("477 spells")
    self.layout.addWidget(self.label_shown_spells_count)  # Add the spell count to this page

    self.filterDict = {}
    self.onFilterUpdate() # make sure that the filter dict is established

    closeButtons = QHBoxLayout()
    self.layout.addLayout(closeButtons)

    self.buttonSave = QPushButton("Confirm changes")
    self.buttonSave.clicked.connect(self.savePreparedSpells)
    closeButtons.addWidget(self.buttonSave)

    self.buttonCloseWindow = QPushButton("Cancel")
    self.buttonCloseWindow.clicked.connect(self.closePreparationPage)
    closeButtons.addWidget(self.buttonCloseWindow)




    # Auto-filter some things!
    
    # Only show the selected class's spells for non-Cantrips pages
    if className != "Cantrips":
      items = [self.filter_valid_casters.item(x) for x in range(self.filter_valid_casters.count())]
      for item in items:
        if item.text() == className:
          item.setSelected(True)
        else:
          item.setSelected(False)

    elif className == "Cantrips": # Limit to only classes which this character has
      items = [self.filter_valid_casters.item(x) for x in range(self.filter_valid_casters.count())]
      for item in items:
        if item.text() in self.character.castersPlusLevels:
          item.setSelected(True)
        else:
          item.setSelected(False)

    
    # Only show levels for which you have slots
    if className != "Cantrips":
      items = [self.filter_level.item(x) for x in range(self.filter_level.count())]
      for item in items:
        if item.text() == "Cantrip":
          itemLvl = 0
        else: 
          itemLvl = int(item.text()[5:])
          
        if self.character.maxSlots[itemLvl] == 0:
          item.setSelected(False)
        else:
          item.setSelected(True)


    # IF this is a wizard's Prepare page, ensure that the UI is properly initialized
    if className == "Wizard" and mode == "Prepared":
      self.toggleSpellbookFilter()  # must update the UI to show the default filtering

    # Hide or show only cantrips as necessary
    if className == "Cantrips":
      self.filter_level.item(0).setSelected(True)
    else:
      self.filter_level.item(0).setSelected(False)





  def clearAllPreparedSpells(self):
    for key in self.spellEntryDict:
      self.spellEntryDict[key].uncheckAll()
    self.chosenSpells.clear()
    self.updateSpellPane()
    
    
  def savePreparedSpells(self):
    # Remove all spells in this category to overwrite
    if self.mode == "Cantrips":

      for classname in self.character.spellLists:
        self.character.spellLists[classname]["Cantrips"] = []

    else:

        self.character.spellLists[self.className][self.mode] = []


    # Add new spells
    for dictentry in self.chosenSpells:
      if dictentry["info"] in CLASSNAMES: # it's a cantrip
        self.character.addSpell(dictentry["info"], allSpellsDict[dictentry["slug"]], self.mode)
      else: # it's not a cantrip (class is stored in me)
        self.character.addSpell(self.className, allSpellsDict[dictentry["slug"]], self.mode)


    self.updateCharacterTabs()
    print(self.character.spellLists)
    saveCharacters()
    self.closePreparationPage()


  def closePreparationPage(self):
    for index in range(self.tabWidget.count()):
      if self.tabWidget.tabText(index) == self.origTitle:
        self.tabWidget.setCurrentIndex(index)
        break
    
    for index in range(self.tabWidget.count()):
      if self.tabWidget.tabText(index) == self.tabTitle:
        self.tabWidget.removeTab(index)
        break

  def toggleSpellbookFilter(self):
    print("ToggleSpellbookFilter")
    if self.spellbookToggle.isChecked() == True:
      # Limit to only spellbook items
      for key in self.spellEntryDict:
        if key in self.character.spellLists[self.className]["Spellbook"]:
          self.spellEntryDict[key].forceHide = False
        else:
          self.spellEntryDict[key].forceHide = True
          print("ForceHide "+key)
    else:
      # No limit
      for key in self.spellEntryDict:
        self.spellEntryDict[key].forceHide = False
    
    self.updateSpellsShown()



  # Upon tab creation, populates ChosenSpells with all the character's preexisting spells
  def initializeChosenSpells(self):
    # self.mode = Known, Prepared, Cantrips
    self.chosenSpells = []
    if self.mode != "Cantrips":
      for slug in self.character.spellLists[self.className][self.mode]:
        self.chosenSpells.append({"slug":slug, "info":allSpellsDict[slug].level})
    else:
      for className in self.character.spellLists: # Bard, Cleric
        for slug in self.character.spellLists[className]["Cantrips"]:
          self.chosenSpells.append({"slug":slug, "info":className})
          
  # Refreshes the spell pane display
  def updateSpellPane(self):
    self.preparationPane.clear() # clear it so we can repopulate it
    for dictentry in self.chosenSpells:
      string = "["+str(dictentry["info"])+"] "+str(allSpellsDict[dictentry["slug"]].name)
      self.preparationPane.addItem(string)
      # TODO: should we check to ensure there aren't duplicates first?
    self.preparationPane.sortItems()
    self.updatePreparedCountLabel()
    print("Chosen spells:")
    print(self.chosenSpells)

  # Unprepares a spell from the spell pane display
  def unprepareSpell(self, item):
    # item is the QListWidgetItem with the thing
    string = item.text()
    dictentry = self.getChosenSpellEntryFromText(string)
    if dictentry != None:
      self.spellEntryDict[dictentry["slug"]].uncheckForClassFromPane(dictentry["info"])
      self.removeFromChosenSpells(dictentry["info"], dictentry["slug"])

  # Prepares a spell given the slug and info
  def addToChosenSpells(self, info, slug):
    dictentry = {"slug":slug,"info":info}
    # TODO: self.spellEntryDict[dictentry["slug"]].uncheckForClass(dictentry["info"])
    if dictentry not in self.chosenSpells:
      self.chosenSpells.append(dictentry)
      self.updateSpellPane()
    

  # Prepares a spell given the slug and info
  def removeFromChosenSpells(self, info, slug):
    dictentry = {"slug":slug,"info":info}
    # TODO: self.spellEntryDict[dictentry["slug"]].uncheckForClass(dictentry["info"])
    if dictentry in self.chosenSpells:
      self.chosenSpells.remove(dictentry)
      self.updateSpellPane()
    
  # Gets the SpellEntry corresponding to a spell pane entry's text
  def getChosenSpellEntryFromText(self, text):
    for dictentry in self.chosenSpells:
      string = "["+str(dictentry["info"])+"] "+str(allSpellsDict[dictentry["slug"]].name)
      if text == string:
        return dictentry

    return None
  
  def updatePreparedCountLabel(self):
    if self.mode!="Cantrips":
    #☑☐
      if not self.isIgnoringCap:
        self.preparedSpellsCount.setText(str(len(self.chosenSpells))+"/" + str(self.character.spellListDetails[self.className]["max"+self.mode]))
      else:
        self.preparedSpellsCount.setText(str(len(self.chosenSpells))+"/(no maximum)")
      return
    else:
      counts = {}
      for className in self.character.castersPlusLevels:
          counts[className] = 0

      for dictentry in self.chosenSpells:
        counts[dictentry['info']] += 1

    text = ""
    print(self.character.spellListDetails)
    for key in counts:
      print(key)
      correspondingMaximum = self.character.spellListDetails[key]["Cantrips"]
      if not self.isIgnoringCap:
        text = "\n".join([text, key + ": " + str(counts[key]) +"/" + str(correspondingMaximum)]) 

      else:
        text = "\n".join([text, key + ": " + str(counts[key]) +"/(no maximum)"]) 
      # self.spellListDetails[className]["maxKnown"] 

    self.preparedSpellsCount.setText(text.strip())
  
  def countPreparedCantripsInClass(self, className):
    currentCount = 0
    for dictentry in self.chosenSpells:
      if dictentry['info']==className:
        currentCount += 1

  def doToggleClassRestriction(self):
    if self.toggleRestrictByClass.isChecked():
      for spellEntryKey in self.spellEntryDict:
        self.spellEntryDict[spellEntryKey].showAllCheckboxesCantrip()
    else:
      for spellEntryKey in self.spellEntryDict:
        self.spellEntryDict[spellEntryKey].hideAllCheckboxesCantrip()

  def doToggleIgnoreCap(self):
    self.isIgnoringCap = self.toggleIgnoreCap.isChecked()
    self.updatePreparedCountLabel()