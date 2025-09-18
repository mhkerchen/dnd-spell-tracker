
from Spell import allSpellsDict
from MidsizeSpellPaneEntry import MidsizeSpellPaneEntry

from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

from Helpers import selectAllEntries

class Tab(QWidget):
  def __init__(self, tabWidget, name):
      
      # Creates a tab in the given tabWidget.
      # The tab will contain a reference to its own layout (accessible via self.layout),
      # as well as its parental widget. 
      super().__init__()
      

      self.tabWidget = tabWidget
      tabWidget.addTab(self, name)


  def findParentWidget(self, widget):
    if widget.tabText(0) == "Spell Reference":
      return widget
    # else, we need to get the tabWidget of this tab
    else:
      return self.findParentWidget(widget.parent().tabWidget)
        
  def updateCharacterTabs(self):
    # finds the uppermost tab widget
    parentWidget = self.findParentWidget(self.tabWidget)
    characterTabWidget = None
    for i in range(parentWidget.count()): # Find the tab containing the character sheets
      if parentWidget.tabText(i) == "Character Sheets":
        characterTabWidget = parentWidget.widget(i).characterSheetTabWidget
        break

    for i in range(characterTabWidget.count()): # Iterate over all the characters
      classTabWidget = characterTabWidget.widget(i).widgetHoldingClasses

      for j in range(classTabWidget.count()): # Iterate over each class for each character

        if type(classTabWidget.widget(j)).__name__ == "CharacterClassSubtab": # Only include character class subtabs (i.e. exclude preparation panes)

          classTabWidget.widget(j).refresh()



  def getAllTabs(self):
    tabs = []
    for tab in range(self.tabWidget.count()):
      self.tabWidget.widget(tab)
      tabs.append(self.tabWidget.widget(tab))
    return tabs
  
  def getTab(self, tabName):
    for tab in range(self.tabWidget.count()):
      curText = self.tabWidget.tabText(tab)
      curTab = self.tabWidget.widget(tab)
      if curText == tabName:
        return curTab
    
    return None
  

  # Finds and switches to a sibling tab
  def switchToTab(self, tabName):
    for index in range(self.tabWidget.count()):
      if self.tabWidget.tabText(index) == tabName:
        self.tabWidget.setCurrentIndex(index)


  def renameTab(self, newTabName):
    for index in range(self.tabWidget.count()):
      if self.tabWidget.widget(index) == self:
        if self.tabWidget.tabText(index)!=newTabName:
          self.tabWidget.setTabText(index, newTabName)
          return


    # For example: when called by an Aylin tab in the character screen, this will return the topmost tab widget.
  def getParentTabWidget(self):
    return self.tabWidget.parent().parent().parent()
  
  
  # For example: when called by an Aylin tab in the character screen, this will return the Character Sheets tab's content widget.
  def getParentTab(self):
    return self.parent().parent().parent()
  



  def onFilterUpdate(self):
      filterDict = {}
      filterDict["level"] = []
      items = self.filter_level.selectedItems()
      for i in items:
          if (i.text() == "Cantrip"):
            
            filterDict["level"].append("0")
          else:
            filterDict["level"].append(i.text()[6:])
            

      filterDict["valid_casters"] = []
      items = self.filter_valid_casters.selectedItems()
      for i in items:
        filterDict["valid_casters"].append(i.text())
            

      filterDict["school"] = []
      items = self.filter_school.selectedItems()
      for i in items:
        filterDict["school"].append(i.text().lower())
            

      filterDict["source_book"] = []
      items = self.filter_source.selectedItems()
      for i in items:
        filterDict["source_book"].append(i.text())

      filterDict["misc_filters"] = []
      items = self.filter_misc.selectedItems()
      for i in items:
        filterDict["misc_filters"].append(i.text())
            


      self.filterDict = filterDict
      self.updateSpellsShown()


  def updateSpellsShown(self):
      
      print("updating spells shown")
      
      string = self.searchbar.text()

      shownCount = 0
      
      # Must skip the first entry -- it's a VBox, not a SpellPaneEntry
      for i in range(1, len(self.spellsContainer.children())):
        curWidget = self.spellsContainer.children()[i]
        if curWidget.forceHide:
          curWidget.hide()
        elif curWidget.spellObj.passesFiltersSimple(self.filterDict) and curWidget.spellObj.passesFuzzyMatchStrict(string):
          if curWidget.isHidden():
            curWidget.show()
          shownCount += 1
        else:
          if not curWidget.isHidden():
            curWidget.hide()

          
      self.label_shown_spells_count.setText(str(shownCount)+" spells shown ("+str(len(allSpellsDict)-shownCount)+" hidden by current filters)")
      self.spellsContainer.adjustSize()


 

          



  def createFilterListView(self, items, layout, x, y, startSelected=True):
      
    widget = QListWidget()
    widget.setSelectionMode(QAbstractItemView.MultiSelection)
    widget.setFixedSize(x,y)
    widget.addItems(items)
    if startSelected:
      selectAllEntries(widget)

    widget.itemSelectionChanged.connect(self.onFilterUpdate)
    layout.addWidget(widget)

    return widget
  