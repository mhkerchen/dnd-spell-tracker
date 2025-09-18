

from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *



# Updates the class spell sheets

def selectAllEntries(ListObj):
   items = [ListObj.item(x) for x in range(ListObj.count())]
   for item in items:
      item.setSelected(True)



def isInteger(string):
  try: 
     int(string)
  except:
     return False
  else:
     return True