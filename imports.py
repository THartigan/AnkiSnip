import json
import urllib.request
import urllib.error
import os
#import tkinter.messagebox as mb
from PyQt5.QtWidgets import QMessageBox

def request(action, **params):
    return {'action': action, 'params': params, 'version': 6}

def invoke(action, **params):
    requestJson = json.dumps(request(action, **params)).encode('utf-8')
    print(requestJson)
    try:
        response = json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:8765', requestJson)))
    except urllib.error.URLError as e:
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Critical)
        msg.setText("Error")
        msg.setInformativeText('urllib request failed. Make sure AnkiConnect is running!')
        msg.setWindowTitle("Error")
        msg.exec_()
        #mb.showerror("Fatal Error", "There was a fatal error communicating with Anki. This probably means you need to start AnkiConnect!")
        raise Exception(e.reason)
    if len(response) != 2:
        raise Exception('response has an unexpected number of fields')
    if 'error' not in response:
        raise Exception('response is missing required error field')
    if 'result' not in response:
        raise Exception('response is missing required result field')
    if response['error'] is not None:
        raise Exception(response['error'])
    return response['result']

def get_decknames():
    return invoke('deckNames')

def make_new_card(question, deck, tags):
    tags.append("AnkiSnip")
    basic_fields = {}
    basic_fields["Front"] = question
    basic_fields["Back"] =  ""
    picture = {}
    directory = os.getcwd()
    picture["path"] = directory + "/imgcap.png"
    picture["filename"] = "imgcap.png"
    picture["fields"] = ["Back"]
    new_note = {}
    new_note["deckName"] = deck
    new_note["modelName"] = "Basic-4a110"
    new_note["fields"] = basic_fields
    new_note["tags"] = tags
    new_note["picture"] = [picture]
    invoke('addNote', note = new_note )