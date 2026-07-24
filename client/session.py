import customtkinter as ctk, threading as th,time, numpy as np, cv2 as cv, sys # for gui
from client import ClientComunication as cc # for comunication peer to peer
from layout import Layout as ly # for layout gui 

class Interface(ctk.CTk):

    global lyo
    lyo = ly()  # layout object used to generate pages' layout

    def __init__(self,client):
        ctk.CTk.__init__(self)
        self.client = client    # used for the comunication
        self.protocol("WM_DELETE_WINDOW", self.chiusura)    # handle the closure of the window
        self.nUsers = 1         # count the number of users in the room
        self.bindUsersCam = {}  # used to bind a user to a label where his cam will be displayed
        self.cam = True
        self.stop = False
        self.filter = "Default"

    # function for close session (end the application)
    def chiusura(self):
        if hasattr(self,"ids"):
            self.client.close(self.ids[0],self.ids[1])
        self.destroy()

    # function that initializes home gui
    def home(self):
        lyo.home(self)
    
    # function that initializes room gui
    def room(self,code,names):
        label = lyo.room(self,code,self.nUsers) 
        
        print(names," ",label)

        if names and label:
            for i,j in zip(names,label):
                self.bindUsersCam[i] = j

        threadManCamRecv = th.Thread(target=gestoreRecvCam)    # thread that manages the other client cams
        threadManCamRecv.start()

        threadManCamSend = th.Thread(target=gestoreSendCam)     # thread that manages the cam in local
        threadManCamSend.start()
    
    # function to leave the room
    def closeRoom(self):
        client.closeRoom(self.ids[0],self.ids[1])
        
        #reset information
        self.nUsers = 1      
        self.bindUsersCam = {}  
        self.cam = True

        self.stop = True

        lyo.home(self)
        
    # function that lock the cam
    def toggleCam(self):
        self.cam =  not self.cam 

    def updateFilter(self,filter):
        self.filter = filter

    # function that sends messages to the other user in the room
    def sendMsg(self,msg):
        self.client.sendMsg(msg)

        #creates the message in local
        mainFrame = self.winfo_children()[0]
        frameChat = mainFrame.winfo_children()[0]
        textboxMsg = frameChat.winfo_children()[0]

        lyo.addMsg(textboxMsg,"TU",msg)

    # function for add in the gui the new message incoming     
    def newMsg(self,name,msg):
        mainFrame = self.winfo_children()[0]
        frameChat = mainFrame.winfo_children()[0]
        textboxMsg = frameChat.winfo_children()[0]

        lyo.addMsg(textboxMsg,name,msg)

    # function for enter in a room
    def enterRoom(self,name,code):
        self.ids,codstanza,self.nUsers,names,ret = self.client.connection(name,code)

        if int(ret) == 200:
            self.room(codstanza,names)

    # function for update the number of Users in the room
    def updateUsers(self,p : int,name:str):
        mainFrame = self.winfo_children()[0]
        frameCam = mainFrame.winfo_children()[1]
        self.nUsers = self.nUsers+1 if p else self.nUsers-1 #p is 0 or 1 so if it is take as a condition it will be 1 as True and 0 as False
        labelUser = lyo.generateUsersCam(frameCam,self.nUsers)

        if p:   
            self.bindUsersCam[name] = labelUser[len(labelUser)-1]
        else:
            self.bindUsersCam.pop(name,None)

        #print(self.bindUsersCam)
    
    # function for update the Cam of User in the room 
    def updateCamUser(self,img):
        mainFrame = self.winfo_children()[0]
        frameCam = mainFrame.winfo_children()[1]
        labeCamUser = frameCam.winfo_children()[0]  #takes the first label created

        lyo.updateCamUser(labeCamUser,img)

    #updates cams of the other users
    def updateOtherUsersCam(self,name,img):
        try:
            lyo.updateOtherUsersCam(self.bindUsersCam[name],img)
        except Exception:
            pass

    # function that initializes a PopUp error
    def errorPopUp(self,msg:str):
        lyo.popup_generic_error(self,msg)

client = cc()
app = None

# function that initializes interfaces
def interfacce():
    global client,app

    app = Interface(client)
    app.home()
    #app.errorPopUp("prova")
    app.mainloop()

# function that initializes the manager of messages
def gestoreMsg():
    global client, app
    while True:
        ret = client.listenMsg()
        # value set to 1 if user entered otherwise if the user leave is 0
        if ret[0] == 0:
            app.updateUsers(0,ret[1])
        elif ret[0] == 1:
            app.updateUsers(1,ret[1])
        #recv a new message
        elif ret[0] == 2:
            app.newMsg(ret[1],ret[2])
        elif ret[0] == -1:
            break
        
# function that initializes the manager of incoming cams
def gestoreRecvCam():
    global client, app

    app.stop = False

    while True:
        try:
            ret = client.listenCam()
            # receive an image from another user 
            if ret[0] == 0:
                app.updateOtherUsersCam(ret[1],ret[2])

        except Exception:
            pass

        if app.stop:
            break

#  function that initializes the manager of outgoing cams
def gestoreSendCam():
    quality = 90
    app.stop = False

    deafaultCam = cv.imread('./Client/Image/deafaultCamUser.png',0)
    deafaultCam = cv.cvtColor(deafaultCam, cv.COLOR_BGR2RGB)

    cap = cv.VideoCapture("./client/video1.mp4")
    cap.set(cv.CAP_PROP_FPS, 60)
    while cap.isOpened():
        ret, frame = cap.read()
        if ret:
            
            match(app.filter):
                case "Deafault":
                    frame = cv.cvtColor(frame, cv.COLOR_RGB2BGR)
                    quality = 90
                case "Red based":
                    r = frame.copy()
                    # set blue and green channels to 0
                    r[:, :, 0] = 0
                    r[:, :, 1] = 0
                    frame = r
                    frame = cv.cvtColor(frame, cv.COLOR_RGB2BGR)
                    quality = 90
                case "Upside Down":
                    frame = cv.cvtColor(frame, cv.COLOR_RGB2BGR)
                    frame = cv.flip(frame,0)
                    quality = 90
                case "Blur":
                    frame = cv.cvtColor(frame, cv.COLOR_RGB2BGR)
                    quality = 30
                case "Gray scale":
                    frame = cv.cvtColor(frame, cv.COLOR_RGB2GRAY)
                    quality = 90

            
            try:
                if app.cam:
                    app.updateCamUser(frame)
                else:
                    app.updateCamUser(deafaultCam)
            except Exception as e:
                print(e)
            if app.cam:
                client.sendCam(frame,quality)
            else:
                client.sendCam(deafaultCam,90)
            
        if app.stop:
            break

    cap.release()


if __name__ == "__main__":
    threadManMsg = th.Thread(target=gestoreMsg)    #thread that manage incoming messages and user entering and leaving the room
    threadManMsg.start()

    threadInterface = th.Thread(target=interfacce)  #thread that manage the ui
    threadInterface.start()
    