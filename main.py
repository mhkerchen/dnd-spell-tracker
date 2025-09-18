# from bs4 import BeautifulSoup
import datetime

starttime = datetime.datetime.now()
print("Start imports: "+str(datetime.datetime.now()-starttime))

from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

import Character

from SpellReferenceTab import SpellReferenceTab
from CreateCharacterPage import CreateCharacterPage
from CharacterDirectory import CharacterDirectory
from SettingTab import SettingTab
print("End imports: "+str(datetime.datetime.now()-starttime))

# TODO: Add Warlock invocations

# This makes the window have its own icon :)
import ctypes
myappid = 'dndspellmanager.mhk.v01' # arbitrary string
ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)




class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowIcon(QIcon('resources/logo256.png'))

        # Initialize the window
        self.setWindowTitle("Spell Manager 5e || v0.21")
        
        # Initialize the tab system

        self.tabWidget = QTabWidget()
        windowWidget = QWidget()
        self.setCentralWidget(windowWidget)

        # Layout holds just one dude, the tab system
        layout = QVBoxLayout()
        windowWidget.setLayout(layout)
        layout.addWidget(self.tabWidget)

        print("Start building tabs: "+str(datetime.datetime.now()-starttime))
        SpellReferenceTab(self.tabWidget)
        CreateCharacterPage(self.tabWidget)
        CharacterDirectory(self.tabWidget)
        #SettingTab(self.tabWidget)
        print("End building tabs: "+str(datetime.datetime.now()-starttime))
        

    # Overrides closeEvent to always save before close. 
    def closeEvent(self, event):
        Character.saveCharacters()
        event.accept() # let the window close





app = QApplication([])
#app.setAttribute(Qt.AA_EnableHighDpiScaling)

window = MainWindow()
window.show()

app.exec()
