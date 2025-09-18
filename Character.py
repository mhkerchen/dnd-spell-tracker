from math import ceil
from pandas import read_csv

from pickle import dump, load
import os

# Read in data for building characters

full_casters_dataframe = read_csv("resources/full-caster-slots.csv")
half_casters_dataframe = read_csv("resources/half-caster-slots.csv")
warlock_spellslots_dataframe = read_csv("resources/warlock-slots.csv")
artificer_spellslots_dataframe = read_csv("resources/warlock-slots.csv")

# (if it's not in either it's a full caster)
half_casters_list = ["Paladin", "Ranger"]
special_casters_list = ["Warlock", "Artificer"]

# lists of casters by traits
wisdom_casters_list = ["Druid", "Cleric", "Ranger"]
charisma_casters_list = ["Paladin", "Bard", "Sorcerer", "Warlock"]
intelligence_casters_list = ["Wizard"]
preparation_casters_list = ["Cleric", "Druid", "Paladin", "Wizard", "Artificer"]
known_casters_list = ["Ranger", "Bard", "Sorcerer", "Warlock"]
spellbook_casters_list = ["Wizard"]

userCharacters = []




class Character():
  def __init__(self, name, castersPlusLevels, intelligence, wisdom, charisma):
      
    self.spellLists = {}
    self.spellListDetails = {}
    self.currentSlots = {0:0, 1:0, 2:0, 3:0, 4:0, 5:0, 6:0, 7:0, 8:0, 9:0}
    self.castersPlusAttr = {}

    self.updateInfo(name, castersPlusLevels, intelligence, wisdom, charisma)

    # Set total amounts of cantrips
    # TODO Should go in updateInfo
    


  def updateInfo(self, name, castersPlusLevels, intelligence, wisdom, charisma):

    self.name = name 

    self.intelligence = intelligence 
    self.wisdom = wisdom 
    self.charisma = charisma 

    self.castersPlusLevels = castersPlusLevels # e.g. {"Paladin" : 3}

    self.maxSlots = determineSpellSlots(castersPlusLevels)

    # Only adjust the caps of remaining slots DOWNWARD, not UPWARD
    for slot in self.currentSlots:
      if self.currentSlots[slot] > self.maxSlots[slot]:
        self.currentSlots[slot] = self.maxSlots[slot]
    
    
    self.totalLvl = 0

    # TODO: remove classes that are no longer part of this character
    for caster in castersPlusLevels:
        if caster not in self.spellLists:
          self.addClass(caster, castersPlusLevels[caster])
          

    # Calculate proficiency bonus (after having calculated the total level)
    self.proficiency = 1 + ceil(self.totalLvl/4)


    totalCantrips = 0
    for classname in self.castersPlusLevels:
      classCantrips = getSlotsClassname(classname, self.castersPlusLevels[classname], 0)
      if not classname in self.spellListDetails:
        self.spellListDetails[classname] = {}
      self.spellListDetails[classname]["Cantrips"] = classCantrips
      totalCantrips += classCantrips
    self.spellListDetails["Cantrips"] = {}
    self.spellListDetails["Cantrips"]["maxCantrips"] = totalCantrips

  def addClass(self, className, classLevel):
        self.totalLvl += classLevel
        if className in wisdom_casters_list:
          self.castersPlusAttr[className] = self.wisdom 
        if className in charisma_casters_list:
          self.castersPlusAttr[className] = self.charisma 
        else:
          self.castersPlusAttr[className] = self.intelligence 

        # for each newly added class, setup their spell lists
        if className not in self.spellLists:
          # initialize them
          self.spellLists[className] = {}
          self.spellListDetails[className] = {}
          
          # set currently prepared spells, which bank they can cast from, and how many spells they can have in that bank
          if className in known_casters_list:
            self.spellLists[className]["Known"] = []
            self.spellListDetails[className]["canCastFrom"] = "Known"
            self.spellListDetails[className]["maxKnown"] = calculateSpellsKnown(className, classLevel)

          if className in spellbook_casters_list:
            self.spellLists[className]["Spellbook"] = []
            self.spellListDetails[className]["maxSpellbook"] = 500 # essentially infinite.

          if className in preparation_casters_list:
            self.spellLists[className]["Prepared"] = []
            self.spellListDetails[className]["canCastFrom"] = "Prepared"
            # max prepared number depends on if it's a half or full caster 
            if className in half_casters_list:
              self.spellListDetails[className]["maxPrepared"] = int(classLevel/2) + self.castersPlusAttr[className]
            else:
              self.spellListDetails[className]["maxPrepared"] = classLevel + self.castersPlusAttr[className]

        if "Cantrips" not in self.spellLists[className]:
          self.spellLists[className]["Cantrips"] = []


  def recoverAllSlots(self):
     for slot in self.currentSlots:
        self.currentSlots[slot] = self.maxSlots[slot]

  # Adds a spell to the caster by category.
  def addSpell(self,caster,spell,category):
    if spell.slug not in self.spellLists[caster][category]:
      self.spellLists[caster][category].append(spell.slug)
      #updateTabs()

  # Removes a spell from the caster in the given category. 
  def removeSpell(self,caster,spell,category):
    while spell.slug in self.spellLists[caster][category]:
      self.spellLists[caster][category].remove(spell.slug)
    #updateTabs()





# Calculates how many spells are known per level for the four weird classes
# (Bard, Warlock, Ranger, Sorcerer)
# Returns an int
def calculateSpellsKnown(className, classLevel):
  spellsKnown = 0
  if className == "Ranger":
    if classLevel > 1:
      spellsKnown = int((classLevel+3) / 2)
    
  elif className == "Warlock":
    if classLevel < 10:
      spellsKnown = classLevel+1
    else:
      spellsKnown = int((classLevel+11)/2)

  elif className == "Sorcerer":
    if classLevel < 12:
      spellsKnown = classLevel+1
    elif classLevel < 19:
      spellsKnown = int((classLevel+13)/2)
    else:
      spellsKnown = 15

  elif className == "Bard":
    if classLevel < 10:
      spellsKnown = classLevel+3
    elif classLevel > 17:
      spellsKnown = 22

    else:
      effectiveClassLvl = classLevel
      if classLevel >= 13:
         effectiveClassLvl = classLevel-4
         spellsKnown = 4
      else:
         spellsKnown = 0
      if effectiveClassLvl == 9:
         spellsKnown += 12
      if effectiveClassLvl == 10:
         spellsKnown += 14
      if effectiveClassLvl == 11:
         spellsKnown += 15
      if effectiveClassLvl == 12:
         spellsKnown += 15
      if effectiveClassLvl == 13:
         spellsKnown += 16

  return spellsKnown

# Determines how many spell slots of each level are granted, given a level dict. 
# Returns a dictionary
def determineSpellSlots(casterLevelsDictRaw):
  slotsDict = {}
  casterLevelsDict = {}
  caster = ""
  casterLvl = 0
  for key in casterLevelsDictRaw.keys():
    if casterLevelsDictRaw[key] != "" and casterLevelsDictRaw[key] != 0:
        casterLevelsDict[key] = int(casterLevelsDictRaw[key])
        caster = key
        casterLvl = int(casterLevelsDictRaw[key])

  # nothing selected
  if len(casterLevelsDict) == 0:
     return {}
  if len(casterLevelsDict) == 1:
    # get the caster's class
    for key in casterLevelsDict.keys():
      if casterLevelsDict[key] != "" and casterLevelsDict[key] != 0:
        caster = key
        casterLvl = int(casterLevelsDict[key])
        break
    
    if (caster in special_casters_list):
      # these guys use a special dataframe
      if caster=="Warlock":
        chosenFrame = warlock_spellslots_dataframe
      if caster=="Artificer":
        chosenFrame = artificer_spellslots_dataframe
    elif (caster in half_casters_list):
      chosenFrame = half_casters_dataframe
    else:
      chosenFrame = full_casters_dataframe

    for lvl in range(10):
      slotsDict[lvl] = getSlots(chosenFrame, casterLvl, lvl)
    return slotsDict
  
  if len(casterLevelsDict) > 1:
    caster = "Multiclass"
    casterLvl = 0
    # determine what your multiclass level is
    for key in casterLevelsDict.keys():
      if casterLevelsDict[key] != "" and casterLevelsDict[key] != 0:
        if key in half_casters_list:
          casterLvl += int(casterLevelsDict[key]/2)
        else:
          casterLvl += int(casterLevelsDict[key])

    chosenFrame = full_casters_dataframe

    for lvl in range(10):
      slotsDict[lvl] = getSlots(chosenFrame, casterLvl, lvl)

    return slotsDict


# Gets the number of slots a character of some level, in some category of caster, will get for a level X spell
def getSlots(dataframe, character_level, spellslot_level):
  return dataframe[str(spellslot_level)][int(character_level)]


# Gets the number of slots a character of some level, in some category of caster, will get for a level X spell
def getSlotsClassname(className, character_level, spellslot_level):
  if className in half_casters_list:
    dataframe = half_casters_dataframe
  elif className == "Warlock":
    dataframe = warlock_spellslots_dataframe
  elif className == "Artificer":
    dataframe = warlock_spellslots_dataframe
  else:
    dataframe = full_casters_dataframe
  return getSlots(dataframe, character_level, spellslot_level)







def saveCharacters():

  # try pickling first so if it crashes and deletes, the saves are safe  
  with open("Characters/characters-temp.pkl", "wb") as tempfile:
    dump(userCharacters, tempfile) # pickle

  tempfile.close()

  # assuming no problems we can now save to the actual save
  with open("Characters/characters-temp.pkl",'rb') as tempfile, open('Characters/characters.pkl','wb') as file: 
      
      
    # write content to second file 
    file.write(tempfile.read())

  tempfile.close()


def loadCharacters():
   global userCharacters 
   fileLocation = "Characters/characters.pkl"
   if os.path.isfile(fileLocation):
    if os.stat(fileLocation).st_size == 0:
        userCharacters = []
    else:
      with open(fileLocation, "rb") as f:
          userCharacters=load(f) # pickle
   else:
     if not os.path.isdir("Characters"):
      os.makedirs("Characters")
     userCharacters = []


  
   
loadCharacters()

for character in userCharacters:
  print(character.name)
  print(character.castersPlusAttr)

  #Backwards compatibility:
  totalCantrips = 0
  for classname in character.castersPlusLevels:
    classCantrips = getSlotsClassname(classname, character.castersPlusLevels[classname], 0)
    character.spellListDetails[classname]["Cantrips"] = classCantrips

    totalCantrips += classCantrips
  character.spellListDetails["Cantrips"] = {}
  character.spellListDetails["Cantrips"]["maxCantrips"] = totalCantrips

  
  # for classname in character.castersPlusLevels:
  #   character.spellLists[classname]["Cantrips"] = {"blade-ward","dancing-lights","friends"}
    