
from pickle import load,dump
class Spell():
  def __init__(self, text):
    textSplit = text

    self.slug = textSplit[0].strip()
    self.name = textSplit[1].strip()
    self.casting_time = textSplit[2].strip()
    self.cast_range = textSplit[3].strip()
    self.components = textSplit[4].strip().split(",")
    self.components_materials = textSplit[5].strip()
    self.duration = textSplit[6].strip()
    self.valid_casters = textSplit[7].strip().split(",")
    self.school = textSplit[8].strip()
    self.level = int(textSplit[9].strip())
    self.source_book = textSplit[10].strip()
    self.ritual = textSplit[11].strip()
    
    self.desc = "\n".join(textSplit[12:])  # all lines after the 12th
    
    self.hasValuedComponent = any(char.isdigit() for char in self.components_materials)
    self.isConcentration = ("concentration" in self.duration.lower())

    self.pastSearchText = ""
    self.pastSearchTextResult = True

  def toString(self):
    return self.slug+"\n"+self.name+"\n"+self.casting_time+"\n"+self.cast_range+"\n"+",".join(self.components)+"\n"+self.components_materials+"\n"+self.duration+"\n"+",".join(self.valid_casters)+"\n"+self.school+"\n"+self.level+"\n"+self.source_book+"\n"+str(self.ritual)+"\n"+self.desc+"\n"

  def isValid(self):
    if (self.slug!="N/A" and self.name!="N/A" and self.desc!="N/A" and self.casting_time!="N/A" and self.cast_range!="N/A" and self.duration!="N/A" and self.school!="N/A" and self.level!="N/A" and self.source_book!="N/A"):
      if ( str(self.components)!='["N/A"]' and self.components_materials!='N/A' and str(self.valid_casters)!='["N/A"]'):
          return True
    return False
     
  # Checks to see if this spell passes the filters of the dropdown boxes
  def passesFiltersSimple(self, filterDict):
    if ("level" in filterDict.keys()):
      if not (str(self.level) in filterDict["level"]):
        return False 
    if ("school" in filterDict.keys()):
      if not (self.school in filterDict["school"]):
        return False
    if ("source_book" in filterDict.keys()):
      if not (self.source_book in filterDict["source_book"]):
        return False
    
    # This spell can be cast by AT LEAST one of the selected classes:
    if ("valid_casters" in filterDict.keys()):
      if set(self.valid_casters).isdisjoint(set(filterDict["valid_casters"])):
        return False
      
    if ("misc_filters" in filterDict.keys()):
      if ("Show only ritual spells" in filterDict["misc_filters"]) and (self.ritual == "False"):
          return False 
      if ("Forbid ritual spells" in filterDict["misc_filters"]) and (self.ritual == "True"):
          return False
      
      if ("Forbid concentration spells" in filterDict["misc_filters"]) and (self.isConcentration==True):
          return False 
      if ("Show only concentration spells" in filterDict["misc_filters"]) and (self.isConcentration==False):
          return False
      
      if ("Forbid spells w/ expensive components" in filterDict["misc_filters"]) and (self.hasValuedComponent==True):
          return False 
      if ("Show only spells w/ expensive components" in filterDict["misc_filters"]) and (self.hasValuedComponent==False):
          return False
      
      if ("Forbid spells w/verbal component" in filterDict["misc_filters"]) and ("V" in self.components):
          return False
      if ("Forbid spells w/somatic component" in filterDict["misc_filters"]) and ("S" in self.components):
          return False
      if ("Forbid spells w/material components" in filterDict["misc_filters"]) and ("M" in self.components):
          return False

    return True
  
  # Adding more keywords *decreases* the amount of spells shown. Order agnostic.
  def passesFuzzyMatchStrict(self, string):
    if not (string == self.pastSearchText):
      self.pastSearchText = string

      stringSplit = string.split(" ")
      self.pastSearchTextResult = True
      text = self.name.lower()+" "+ self.desc.lower() 
      for word in stringSplit:
        if not (word.lower() in text):
          self.pastSearchTextResult = False
          return False
          

    return self.pastSearchTextResult
    





# Fixes any messed up source book parameters in the text
def fixSource(text):
   # source is stored in text[10]
   if "Player" in text[10]:
      text[10]="Player's Handbook"
   if "Xanathar" in text[10]:
      text[10]="Xanathar's Guide to Everything"
   if "Tasha" in text[10]:
      text[10]="Tasha's Cauldron of Everything"
   if "Fizban" in text[10]:
      text[10]="Fizban's Treasury of Dragons"
   return text


allSpellsDict = {}
with open("resources/spells.pkl", "rb") as f:
    allSpellsDict=load(f) # pickle
    #print(allSpellsDict)

