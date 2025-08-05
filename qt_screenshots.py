import sys
from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt, QPoint, QRect
from PyQt5.QtGui import QPixmap, QPainter, QBrush
from PIL import ImageGrab
from PyQt5 import QtCore
import PIL
import imports as imp
import json
import time


global_begin = None
global_destination = None

class Snip(QWidget):
	def __init__(self, images):
		super().__init__()
		layout = QVBoxLayout()
		self.setLayout(layout)
		self.images = images
		self.pix = QPixmap(self.screen().size())
		self.pix.fill(Qt.white)
		self.setWindowOpacity(0.3)
		self.setWindowFlag(Qt.FramelessWindowHint)
		self.editor_mode = False
		self.begin, self.destination = QPoint(), QPoint()	
		self.setWindowFlag(Qt.WindowStaysOnTopHint)

	def paintEvent(self, event):
		# painting
		painter = QPainter(self)
		painter.drawPixmap(QPoint(), self.pix)
		if self.editor_mode:
			self.pix.fill(Qt.white)
		else:
			if not self.begin.isNull() and not self.destination.isNull():
				self.rect = QRect(self.begin, self.destination)
				painter.setBrush(QBrush(Qt.red, Qt.SolidPattern))
				painter.drawRect(self.rect.normalized())

	def mousePressEvent(self, event):
		if event.buttons() & Qt.LeftButton:
			if not self.editor_mode:
				self.begin = event.pos()
				self.destination = self.begin
				self.update()
		if event.buttons() & Qt.RightButton:	
			self.hide()

	def mouseMoveEvent(self, event):
		if event.buttons() & Qt.LeftButton:	
			if not self.editor_mode:
				self.destination = event.pos()
				self.update()

	def mouseReleaseEvent(self, event):
		# Mouse release
		if event.button() & Qt.LeftButton:
			if not self.editor_mode:
				self.images.global_begin = self.begin
				self.images.global_destination = self.destination
				self.editor_mode = True
				self.hide()
				self.update()
				self.close()
				#self.images.get_image(self)
				print("closed successfully")
    
        
class QuestionEditor(QWidget):
	def __init__(self, image, exports):
		super().__init__()
		self.exports = exports
		cacheDict = self.importCache()
		if cacheDict["deckList"] == []:
			decks = imp.get_decknames()
			cacheDict = {"lastDeck" : "", "deckList" : decks, "customTags" : ""}
			self.saveCache(cacheDict)
		self.setWindowTitle("Question Creator")
		wid, hgt = self.find_res(image)
		global global_begin
		global global_destination
		self.setGeometry(global_begin.x(), global_begin.y(), wid, hgt+205)
  
		self.label = QLabel(self)
		self.pixmap = QPixmap(image)
		self.label.setPixmap(self.pixmap)
		self.label.resize(self.pixmap.width(), self.pixmap.height())
  
		self.deck_select_label = QLabel("Deck:", self)
		self.deck_select_label.move(QPoint(0, global_destination.y()-global_begin.y()))
		self.deck_select_label.resize(100,30)
  
		self.deck_box = QComboBox(self)
		self.deck_box.addItems(cacheDict["deckList"])
		self.deck_box.move(QPoint(100, global_destination.y()-global_begin.y()))
		self.deck_box.setMinimumSize(200,30)
		self.deck_box.resize(global_destination.x()-global_begin.x() - 100,35)
		self.deck_box.setCurrentText(cacheDict["lastDeck"])
		
		self.question_line = QPlainTextEdit(self, placeholderText = 'Enter the question here')
		self.question_line.move(QPoint(0, global_destination.y()-global_begin.y()+105))
		self.question_line.resize(global_destination.x()-global_begin.x(), 100)
		self.question_line.installEventFilter(self)
		self.question_line.setFocus()

		self.need_help_label = QLabel("Help", self)
		self.need_help_label.move(QPoint(0, global_destination.y()-global_begin.y()+35))
		self.need_help_label.resize(70,30)

		self.need_help_box = QCheckBox(self)
		self.need_help_box.move(QPoint(70, global_destination.y()-global_begin.y()+35))
		self.need_help_box.setMinimumSize(35,35)

		self.derivation_label = QLabel("Derivation", self)
		self.derivation_label.move(QPoint(110, global_destination.y()-global_begin.y()+35))
		self.derivation_label.resize(130,30)

		self.derivation_box = QCheckBox(self)
		self.derivation_box.move(QPoint(250, global_destination.y()-global_begin.y()+35))
		self.derivation_box.setMinimumSize(35,35)

		self.derivation_label = QLabel("Tags:", self)
		self.derivation_label.move(QPoint(0, global_destination.y()-global_begin.y()+70))
		self.derivation_label.resize(80,35)

		self.extra_tags_line = QLineEdit(self)
		self.extra_tags_line.move(QPoint(110, global_destination.y()-global_begin.y()+70))
		self.extra_tags_line.setMinimumSize(100,30)
		extra_tags_list = cacheDict["customTags"]
		tags_str = ""
		for i, tag in enumerate(extra_tags_list):
			tags_str += tag + " "
			if i != len(extra_tags_list)-1:
				tags_str += ","
		self.extra_tags_line.setText(tags_str)

		self.show()

	def eventFilter(self, obj, event):
		if event.type() == QtCore.QEvent.KeyPress and obj is self.question_line:
			if event.key() == QtCore.Qt.Key_Escape:
				self.close()
			if event.key() == QtCore.Qt.Key_Control:
				# making a new card
				
				self.exports.question_string = self.question_line.toPlainText()
				self.exports.deck = self.deck_box.currentText()
				tags = []
				if self.need_help_box.isChecked():
					tags.append("Help")
				if self.derivation_box.isChecked():
					tags.append("Derivation")
				extra_tags_str = self.extra_tags_line.text()
				if extra_tags_str != "":
					extra_tags_str = extra_tags_str.replace(" ", "")
					extra_tags_list = extra_tags_str.split(",")
					for tag in extra_tags_list:
						tags.append(tag)
						self.exports.custom_tags.append(tag)
				self.exports.tags = tags
				print(self.deck_box.currentText())
				self.close()
				
		return super().eventFilter(obj, event)

	def find_res(self, filename):
		# loading the image
		img = PIL.Image.open(filename)
		
		# fetching the dimensions
		wid, hgt = img.size
		
		# returning the dimensions
		return (wid, hgt)

	def importCache(self):
		# Opening JSON file
		print("opening cache")
		try:
			with open('cache.json', 'r') as openfile:
			
				# Reading from json file
				return json.load(openfile)
		except FileNotFoundError:
			return {"lastDeck": "", "deckList": [], "customTags": ""}

	def saveCache(self, dictionary):
		# Serializing json
		json_object = json.dumps(dictionary, indent=4)
		
		# Writing to json
		with open("cache.json", "w") as outfile:
			outfile.write(json_object)
   
	def updateCache(self, current_deck):
		decks = imp.get_decknames()
		newCache = {"lastDeck" : current_deck, "deckList" : decks, "needsUpdate" : False}
		self.saveCache(newCache)
		
class ImageCap(): 
	def __init__(self) -> None:
		self.global_begin = None
		self.global_destination = None

	def get_image(self):
		print("hiding")
		#snip.hide()
		#snip.update()
		x_posns = sorted([self.global_begin.x(), self.global_destination.x()])
		y_posns = sorted([self.global_begin.y(), self.global_destination.y()])
		self.begin = QPoint(x_posns[0], y_posns[0])
		self.destination = QPoint(x_posns[1], y_posns[1])
		global global_begin
		global global_destination
		global_begin = self.begin
		global_destination = self.destination
		image = ImageGrab.grab(bbox=(self.begin.x(), self.begin.y(), self.destination.x(), self.destination.y()))
		image.save("imgcap.png")

class Exports():
	def __init__(self) -> None:
		self.question_string = None
		self.deck = None
		self.tags = None
		self.custom_tags = []
	
	def finalise(self):
		imp.make_new_card(self.question_string, self.deck, self.tags)
		self.updateCache(self.deck, self.custom_tags)
	
	def updateCache(self, current_deck, custom_tags):
		decks = imp.get_decknames()
		newCache = {"lastDeck" : current_deck, "deckList" : decks, "needsUpdate" : False, "customTags" : custom_tags}
		self.saveCache(newCache)
	
	def saveCache(self, dictionary):
		# Serializing json
		json_object = json.dumps(dictionary, indent=4)
		
		# Writing to json
		with open("cache.json", "w") as outfile:
			outfile.write(json_object)

def run():

	if __name__ == '__main__' or __name__ == 'qt_screenshots':
		# don't auto scale when drag app to a different monitor.
		# QApplication.setAttribute(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
		imgcap = ImageCap()
		exports = Exports()

		app = QApplication(sys.argv)
		app.setStyleSheet('''
			QWidget {
				font-size: 30px;
			}
		''')
		
		snip = Snip(imgcap)
		snip.showMaximized()
		snip.activateWindow()

		# Display window until dismissed
		try:
			sys.exit(app.exec_())
		except SystemExit:
			del app
			time.sleep(0.01)
			print("B")

		imgcap.get_image()
		
		app2 = QApplication(sys.argv)
		app2.setStyleSheet('''
			QWidget {
				font-size: 30px;
			}
		''')
	
		editor = QuestionEditor("imgcap.png", exports)
		editor.show()
	
		# Display editor until dismissed
		try:
			sys.exit(app2.exec_())
		except SystemExit:
			del app2

		exports.finalise()
		print("ended")
run()
