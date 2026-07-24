import customtkinter as ctk, pyperclip, cv2 as cv, math# GUI
from PIL import Image # manipulating images

# --------------------------------------------
    # application layout file
# --------------------------------------------

class Layout:

    global SIZE_WINDOW, SIZE_POPUP, PALETTE, MAX_CHARACTER, cc # making these variables global
    SIZE_WINDOW = (1280,720) # default window size
    SIZE_POPUP = (720,420) # popup window size

    MAX_CHARACTER = 40  # max number of character in message's line
    # graphics colors palette
    PALETTE = {
        "background" : "#06130D",
        "chat_background" : "#191C1A",
        "primary" : "#6EDBA9",
        "primary_hover" : "#65CE9F",
        "secondary_hover" : "#122B1F",
        "stroke_secondary_button" : "#8A938C",
        "stroke_secondary_button_hover" : "#99A09B",
        "stroke_input" : "#38423D",
        "stroke_input_hover" : "#828986",
        "stroke_input_focus" : "#6EDBA9",
        "placeholder_input" : "#879A90",
        "icon" : "#DDF3E8",
        "share_icon" : "#063543",
        "leave_icon" : "#690005",
        "error_icon" : "#93000A",
        "text" : "#DDF3E8",
        "text_dark" :  "#003824"
    }


    # input widget layout 
    def _input(self, master : ctk.CTkFrame,width,height, placeholder_text : str, x : int, y : int,msg:bool):
        img = ctk.CTkImage(dark_image=Image.open("./client/Image/img_input.png"),size = (24,24)) # image keboard
        imgSendHover = None 
        imgSend = None

        font = ctk.CTkFont(family="Poppins",size=21) # window font
        labelImgSend = None

        mainLabel = ctk.CTkTextbox(master,width=width,height=height,fg_color="transparent",bg_color="transparent",corner_radius=6,border_color=PALETTE["stroke_input"],border_width=1,state="disabled")
        mainLabel.place(x=x,y=y)

        inputWidth = width-60 if not msg else width-95
        input = ctk.CTkEntry(mainLabel,width=inputWidth,height=32,placeholder_text=placeholder_text,placeholder_text_color=PALETTE["placeholder_input"],text_color=PALETTE["text"],font=font,fg_color="transparent",bg_color="transparent",border_width=0) 
        input.place(x=55,y=4)

        labelImgInput = ctk.CTkLabel(mainLabel,text="",image=img,width=24,height=24) 
        labelImgInput.place(x=17,y=13)
        
        if msg:
            imgSend = ctk.CTkImage(dark_image=Image.open("./client/Image/send_icon.png"),size = (24,24))
            imgSendHover = ctk.CTkImage(dark_image=Image.open("./client/Image/send_icon_hover.png"),size = (24,24))

            labelImgSend = ctk.CTkLabel(mainLabel,text="",bg_color="transparent",fg_color="transparent",image=imgSend,width=24,height=24)
            labelImgSend.place(x=311,y=12)

        # hover events
        mainLabel.bind("<Enter>", lambda event: mainLabel.configure(border_color=PALETTE["stroke_input_hover"]))
        mainLabel.bind("<Leave>", lambda event: mainLabel.configure(border_color=PALETTE["stroke_input"]))

        input.bind("<Enter>", lambda event: mainLabel.configure(border_color=PALETTE["stroke_input_hover"]))
        input.bind("<Leave>", lambda event: mainLabel.configure(border_color=PALETTE["stroke_input"]))
        input.bind("<Button-1>", lambda event:self._eventFocusInInput(mainLabel,input,labelImgInput,labelImgSend,imgSend,imgSendHover))

        labelImgInput.bind("<Enter>", lambda event: mainLabel.configure(border_color=PALETTE["stroke_input_hover"]))
        labelImgInput.bind("<Leave>", lambda event: mainLabel.configure(border_color=PALETTE["stroke_input"]))
        labelImgInput.bind("<Enter>", lambda event: self._eventFocusOutInput(mainLabel,input,labelImgInput,labelImgSend))

        master.bind("<Button-1>", lambda event: self._eventFocusOutInput(mainLabel,input,labelImgInput,labelImgSend))

        return input

    # default event for focus in input
    def _eventFocusInInput(self,mainLabel:ctk.CTkTextbox,input:ctk.CTkEntry,labelImgInput:ctk.CTkLabel,labelImgSend:ctk.CTkLabel,imgSend:ctk.CTkImage,imgSendHover:ctk.CTkImage):
        mainLabel.configure(border_color=PALETTE["stroke_input_focus"])
        if labelImgSend:
            print("bind")
            labelImgSend.bind("<Enter>",labelImgSend.configure(image=imgSendHover))
            labelImgSend.bind("<Leave>",labelImgSend.configure(image=imgSend))
            labelImgSend.bind("<Button-1>",lambda event: mainLabel.master.master.master.sendMsg(input.get()))
        mainLabel.unbind("<Enter>")
        mainLabel.unbind("<Leave>")
        input.unbind("<Enter>")
        input.unbind("<Leave>")
        labelImgInput.unbind("<Enter>")
        labelImgInput.unbind("<Leave>")

    # default event for focus Out input
    def _eventFocusOutInput(self,mainLabel:ctk.CTkTextbox,input:ctk.CTkEntry,labelImgInput:ctk.CTkLabel,labelImgSend:ctk.CTkLabel):
        mainLabel.configure(border_color=PALETTE["stroke_input"])
        if labelImgSend:
            labelImgSend.unbind("<Enter>")
            labelImgSend.unbind("<Leave>")
            labelImgSend.unbind("<Button-1>")
        mainLabel.unbind("<Return>")
        mainLabel.master.focus()
        mainLabel.bind("<Enter>", lambda event: mainLabel.configure(border_color=PALETTE["stroke_input_hover"]))
        mainLabel.bind("<Leave>", lambda event: mainLabel.configure(border_color=PALETTE["stroke_input"]))
        input.bind("<Enter>", lambda event: mainLabel.configure(border_color=PALETTE["stroke_input_hover"]))
        input.bind("<Leave>", lambda event: mainLabel.configure(border_color=PALETTE["stroke_input"]))
        labelImgInput.bind("<Enter>", lambda event: mainLabel.configure(border_color=PALETTE["stroke_input_hover"]))
        labelImgInput.bind("<Leave>", lambda event: mainLabel.configure(border_color=PALETTE["stroke_input"]))

    # share button widget layout
    def _shareButton(self,master : ctk.CTkFrame, col:int, code:str):
        imgShare = ctk.CTkImage(Image.open("./client/Image/share_icon.png"),size=(24,24))
        imgShareHover = ctk.CTkImage(Image.open("./client/Image/share_icon_hover.png"),size=(24,24))
        buttShare = ctk.CTkButton(master=master, width=24,height=24,image=imgShare,text="",fg_color=PALETTE["chat_background"],hover_color=PALETTE["chat_background"],command= pyperclip.copy(code),border_spacing=0,border_width=0,anchor="center")
        buttShare.grid(row=0,column=col,sticky = "W")

        buttShare.bind("<Enter>", lambda event: buttShare.configure(image= imgShareHover))
        buttShare.bind("<Leave>", lambda event: buttShare.configure(image= imgShare))

    # leave button widget layout
    def _leaveButton(self,master : ctk.CTkFrame, col:int, func):
        imgLeave = ctk.CTkImage(Image.open("./client/Image/leave_icon.png"),size=(24,24))
        imgLeaveHover = ctk.CTkImage(Image.open("./client/Image/leave_icon_hover.png"),size=(24,24))
        buttLeave = ctk.CTkButton(master=master, width=24,height=24,image=imgLeave,text="",bg_color=PALETTE["chat_background"],fg_color=PALETTE["chat_background"],hover_color=PALETTE["chat_background"],command=func,border_spacing=0,border_width=0,anchor="center")
        buttLeave.grid(row=0,column=col,sticky = "E")

        buttLeave.bind("<Enter>", lambda event: buttLeave.configure(image= imgLeaveHover))
        buttLeave.bind("<Leave>", lambda event: buttLeave.configure(image= imgLeave))
    
    """ # toolbar of the video room window
    def _toolbar(self, master : ctk.CTk):
        master._set_appearance_mode("dark")
        menubar = tk.Menu(master)

        # dropdown menu for select the video-mode
        dropDown_menu = tk.Menu(menubar, tearoff=0)
        dropDown_menu.add_command(label="Default", command=lambda: print("not implemented")) # Default video-mode (no filter) (not implemented)
        dropDown_menu.add_command(label="Red based", command=lambda: print("non implemented")) # Red based video-mode (not implemented)
        dropDown_menu.add_command(label="Upside Down", command=lambda: print("non implemented")) # Upside Down video-mode (not implemented)
        dropDown_menu.add_command(label="Blur", command=lambda: print("non implemented")) # Brur video-mode (not implemented)
        dropDown_menu.add_command(label="Gray scale", command=lambda: print("non implemented")) # Gray scale video-mode (not implemented)

        menubar.add_cascade(label="filters", menu=dropDown_menu)
        master.config(menu=menubar)"""


    def _filterButton(self,master : ctk.CTkFrame, col:int):
        window = master.winfo_toplevel()
        font = ctk.CTkFont(family="Poppins",size=12)
        imgFilter = ctk.CTkImage(Image.open("./client/Image/filter_icon.png"),size=(24,24))
        imgFilterHover = ctk.CTkImage(Image.open("./client/Image/filter_icon_hover.png"),size=(24,24))

        comboFilter = ctk.CTkComboBox(master,width=24,height=24,bg_color=PALETTE["chat_background"],fg_color=PALETTE["chat_background"],button_color=PALETTE["chat_background"],border_color=PALETTE["chat_background"],text_color=PALETTE["chat_background"],dropdown_font=font,values=["Default","Red based","Upside Down","Blur","Gray scale"],dropdown_text_color=PALETTE["text"],dropdown_fg_color=PALETTE["background"],dropdown_hover_color=PALETTE["secondary_hover"],command= lambda x: window.updateFilter(comboFilter.get()))
        comboFilter.grid(row=0,column=col,sticky = "w")

        buttFilter = ctk.CTkButton(master=master, width=24,height=24,image=imgFilter,text="",bg_color=PALETTE["chat_background"],fg_color=PALETTE["chat_background"],hover_color=PALETTE["chat_background"],border_spacing=0,border_width=0,anchor="center")
        buttFilter.grid(row=0,column=col,sticky = "")

        buttFilter.bind("<Enter>", lambda event: buttFilter.configure(image= imgFilterHover))
        buttFilter.bind("<Leave>", lambda event: buttFilter.configure(image= imgFilter))
        buttFilter.bind("<Button-1>", lambda event: comboFilter._open_dropdown_menu())
    
    def _camButton(self,master : ctk.CTkFrame, col:int, func):
        imgActiveCam = ctk.CTkImage(Image.open("./client/Image/activeCam_icon.png"),size=(24,24))
        imgDisableCam = ctk.CTkImage(Image.open("./client/Image/disableCam_icon.png"),size=(24,24))
        buttCam = ctk.CTkButton(master=master, width=24,height=24,image=imgActiveCam,text="",bg_color=PALETTE["chat_background"],fg_color=PALETTE["chat_background"],hover_color=PALETTE["chat_background"],command=func,border_spacing=0,border_width=0,anchor="center")
        buttCam.grid(row=0,column=col,sticky = "")

        buttCam.bind("<Button-1>", lambda event: self._eventCamButton(buttCam.winfo_toplevel(),buttCam,imgActiveCam,imgDisableCam))


    def _eventCamButton(self,master:ctk.CTk,buttCam:ctk.CTkButton,imgActiveCam:ctk.CTkImage,imgDisableCam:ctk.CTkImage):
        if master.cam:
            buttCam.configure(image= imgActiveCam)
        else:
            buttCam.configure(image= imgDisableCam)

    # primary button widget layout
    def _primaryButton(self,master : ctk.CTkFrame, width:int, height:int, text:str, x:int, y:int, func):
        font = ctk.CTkFont(family="Poppins",size=21)
        buttonPrimary = ctk.CTkButton(master,width=width, height=height, corner_radius=6, border_spacing=0, text=text, font=font, text_color=PALETTE["text_dark"], bg_color="transparent", fg_color=PALETTE["primary"], hover_color=PALETTE["primary_hover"],anchor="center",command= func)
        buttonPrimary.place(x=x,y=y)
    
    # secondary button widget layout
    def _secondaryButton(self,master : ctk.CTkFrame, width:int, height:int, text:str, x:int, y:int, func):
        font = ctk.CTkFont(family="Poppins",size=21)
        buttonSecondary = ctk.CTkButton(master,width=width, height=height, corner_radius=6, border_spacing=0, text=text, font=font, text_color=PALETTE["primary"], bg_color="transparent", fg_color="transparent",anchor="center",border_width=1,border_color=PALETTE["stroke_secondary_button"], command= func)
        buttonSecondary.place(x=x,y=y)

        # hover events
        buttonSecondary.bind("<Enter>", lambda event: buttonSecondary.configure(border_color=PALETTE["stroke_secondary_button_hover"], fg_color=PALETTE["secondary_hover"]))
        buttonSecondary.bind("<Leave>", lambda event: buttonSecondary.configure(border_color=PALETTE["stroke_secondary_button"],fg_color="transparent"))
    
    # message widget layout
    def _message(self,master:ctk.CTkFrame,userName:str,text:str,x:int,y:int):
        fontText = ctk.CTkFont(family="Poppins",size=12)
        fontUserName = ctk.CTkFont(family="Poppins",size=8)
        labelContainer = ctk.CTkLabel(master,width=312 if len(text)*10 > 312 else len(text)*10+5,height=54+((len(text)//MAX_CHARACTER)-1)*22,text="",corner_radius=8,bg_color="transparent",fg_color=PALETTE["primary"])
        labelContainer.place(x=x,y=y)
        
        labelCorner = ctk.CTkLabel(labelContainer,width=13,height=8,text="",bg_color="transparent",fg_color="transparent")
        labelCorner.place(x=0,y=labelContainer.cget("height")-13)

        if len(text) > MAX_CHARACTER:
            text ="\n".join(text[i:i+MAX_CHARACTER] for i in range(0, len(text), MAX_CHARACTER))

        LabelHeight = labelContainer.cget("height")-15
        labelMsg = ctk.CTkLabel(master=labelContainer,width=labelContainer.cget("width")-24,height=LabelHeight,bg_color="transparent",fg_color="transparent",text_color=PALETTE["text_dark"],font=fontText,text=text,anchor="nw",padx=0,pady=0)
        labelMsg.place(x=5,y=labelContainer.cget("height")-LabelHeight-2)

        userNameHeigh = 12
        labelNomeUtente = ctk.CTkLabel(labelContainer,width=labelContainer.cget("width")-24,height=userNameHeigh,font=fontUserName,anchor="w",text_color=PALETTE["text_dark"],bg_color="transparent",fg_color="transparent",text=userName)
        labelNomeUtente.place(x=5,y=2)
        
        
    
    # main page layout
    def home(self, master : ctk.CTk):

        for i in master.winfo_children():
            i.destroy()

        master.geometry(f"{SIZE_WINDOW[0]}x{SIZE_WINDOW[1]}") # window size
        master.resizable(False,False) # is resizable (x, y)
        master._set_appearance_mode("dark")
        master.title("GMD Live") # title on the top


        font = ctk.CTkFont(family="Poppins",size=67) # window font
        mainFrame = ctk.CTkFrame(master= master,width=SIZE_WINDOW[0],height=SIZE_WINDOW[1],bg_color=PALETTE["background"],fg_color=PALETTE["background"],border_width=0)
        mainFrame.pack()

        # application logo 
        logo = ctk.CTkImage(dark_image=Image.open("./client/Image/logo.png"),size=(157,157)) 
        
        logoLabel = ctk.CTkLabel(mainFrame,text="",image=logo,width=157,height=157)
        logoLabel.place(x=561.5,y=73)

        # application name under logo
        underLogo = ctk.CTkLabel(mainFrame,text="GMD LIVE",width=300,height=100,font = font, text_color=PALETTE["text"]) 
        underLogo.place(x=489.5,y=259)

        # name and room code inputbox init
        nameEntry = self._input(mainFrame,228,48,"Name",383,461,False)
        codEntry = self._input(mainFrame,228,48,"Room Code",383+285,461,False)
        self._primaryButton(mainFrame,168,48,"Crea",408.5,534,lambda: master.enterRoom(nameEntry.get(),None))
        self._secondaryButton(mainFrame,168,48,"Entra",702.5,534,lambda: master.enterRoom(nameEntry.get(),codEntry.get()) if codEntry.get() else print("Error"))

    # layout for Video Frame 1 User on
    def _oneUser(self,master : ctk.CTkFrame):
        for i in  master.winfo_children():
            i.destroy()
            
        labelCam = ctk.CTkLabel(master,width=master.cget("width")-60, height=master.cget("height"),corner_radius=12, text="",bg_color="transparent",fg_color="transparent")
        labelCam.place(x=30,y=0)
    
    # layout for Video Frame 2 Users on
    def _twoUsers(self,master : ctk.CTkFrame):
        for i in  master.winfo_children():
            i.destroy()
            
        labelCam1 = ctk.CTkLabel(master,width=386, height=315,bg_color="transparent",fg_color="transparent",corner_radius=12, text="")
        labelCam1.place(x=39,y=174.5)

        labelCam2 = ctk.CTkLabel(master,width=386, height=315,bg_color="transparent",fg_color="transparent",corner_radius=12, text="")
        labelCam2.place(x=455,y=174.5)

        return labelCam2,
    
    # layout for Video Frame 3 Users on
    def _threeUsers(self,master : ctk.CTkFrame):
        for i in  master.winfo_children():
            i.destroy()
            
        labelCam1 = ctk.CTkLabel(master,width=386, height=315,bg_color="transparent",fg_color="transparent",corner_radius=12, text="")
        labelCam1.place(x=39,y=0)

        labelCam2 = ctk.CTkLabel(master,width=386, height=315,bg_color="transparent",fg_color="transparent",corner_radius=12, text="")
        labelCam2.place(x=455,y=0)

        labelCam3 = ctk.CTkLabel(master,width=386, height=315,bg_color="transparent",fg_color="transparent",corner_radius=12, text="")
        labelCam3.place(x=247,y=master.cget("height")-315)

        return (labelCam2,labelCam3)

    # layout for Video Frame 4 Users on
    def _fourUsers(self,master : ctk.CTkFrame):
        for i in  master.winfo_children():
            i.destroy()
            
        labelCam1 = ctk.CTkLabel(master,width=386, height=315,bg_color="transparent",fg_color="transparent",corner_radius=12, text="")
        labelCam1.place(x=39,y=0)

        labelCam2 = ctk.CTkLabel(master,width=386, height=315,bg_color="transparent",fg_color="transparent",corner_radius=12, text="")
        labelCam2.place(x=455,y=0)

        labelCam3 = ctk.CTkLabel(master,width=386, height=315,bg_color="transparent",fg_color="transparent",corner_radius=12, text="")
        labelCam3.place(x=39,y=master.cget("height")-315)

        labelCam4 = ctk.CTkLabel(master,width=386, height=315,bg_color="transparent",fg_color="transparent",corner_radius=12, text="")
        labelCam4.place(x=455,y=master.cget("height")-315)

        return (labelCam2,labelCam3,labelCam4)


    # function that add the new messagge on chat
    def addMsg(self,master:ctk.CTkTextbox,name:str,msg:str):
        oldmsg = [i for i in master.winfo_children() if isinstance(i,ctk.CTkLabel)]
        oldCoordinates = None

        print(type(master))
        print("Oldmsg: ",oldmsg)

        for i in oldmsg:
            print(i)
            oldCoordinates = (i.winfo_x(),i.winfo_y())
            print(oldCoordinates)
            print(i.cget("height"))
            i.place(x=oldCoordinates[0],y=oldCoordinates[1]-i.cget("height")-10)

        heightMsg = 54+((len(msg)//MAX_CHARACTER)-1)*22
        self._message(master,name,msg,29,490-heightMsg)

    # function that initializes cams based on the number of users
    def generateUsersCam(self,master,nUsers):
        
        print("entrato user ",nUsers)

        match(nUsers):
            case 1:
                ret = self._oneUser(master)
                return ret
            case 2:
                ret = self._twoUsers(master)
                return ret
            case 3:
                ret = self._threeUsers(master)
                return ret
            case 4:
                ret = self._fourUsers(master)
                return ret

    # function for update Cam of user 
    def updateCamUser(self,master:ctk.CTkLabel,img):
        img = ctk.CTkImage(dark_image=Image.fromarray(img),size=(master.cget("width"),master.cget("height")))
        master.configure(image = img)


    # layout for video room window
    def room(self, master : ctk.CTk, code:str,nUsers):
        # destroy every preveous element in the window
        for i in  master.winfo_children():
            i.destroy()

        master._set_appearance_mode("dark")
        master.title("GMD Live")  # mettiamo anche il codice della stanza come nome (GMD Live - xxxxx)?

        mainFrame = ctk.CTkFrame(master= master,width=SIZE_WINDOW[0],height=SIZE_WINDOW[1],bg_color=PALETTE["background"],fg_color=PALETTE["background"],border_width=0)
        mainFrame.pack()

        # frame for chat of room
        frameChat = ctk.CTkFrame(master= mainFrame ,width=370,height=660,fg_color=PALETTE["chat_background"],bg_color=PALETTE["background"], border_width=0, corner_radius=12)
        frameChat.place(x=880,y=30)

        textboxMsg = ctk.CTkTextbox(frameChat,width=370,height=530,fg_color="transparent",bg_color="transparent",state="disable") # contains the messages
        textboxMsg.place(x=0,y=55)

        # frame for buttons of room
        frameButton =  ctk.CTkFrame(master= frameChat ,width=333,height=24,fg_color=PALETTE["chat_background"],bg_color=PALETTE["chat_background"], border_width=0)
        frameButton.place(x=19,y=19)
        frameButton.columnconfigure((0,1,2,3),uniform="a", weight=1,minsize=333/4) #configure a grid to handle buttons' room

        frameCam = ctk.CTkFrame(master= mainFrame ,width=880,height=660,fg_color=PALETTE["background"],bg_color=PALETTE["background"], border_width=0)  # frame that contains cam's
        frameCam.place(x=0,y=30)

        self._input(frameChat,347,48,"inserisci un messaggio",12,593,True) # textbox for chat 
        self._shareButton(frameButton,0, code) # button for sharing the room's code 
        self._filterButton(frameButton,1) # button for select video-filter (not implemented)
        self._camButton(frameButton,2, lambda: master.toggleCam()) # button on/off camera 
        self._leaveButton(frameButton,3, lambda: master.closeRoom()) # button for leaving the room 
        label = self.generateUsersCam(frameCam,nUsers)
        #self._toolbar(master) # toolbar
        return label
        # frame for video of room

    def updateOtherUsersCam(self,label:ctk.CTkLabel,img):
        img = ctk.CTkImage(dark_image=Image.fromarray(img),size=(386,315))
        label.configure(image=img)  


    # layout for generic error popups
    def popup_generic_error(self, master : ctk.CTk, msg : str):

        topLevelErrorWindow = ctk.CTkToplevel(master)

        topLevelErrorWindow.geometry(f"{SIZE_POPUP[0]}x{SIZE_POPUP[1]}") # window size
        topLevelErrorWindow.resizable(False,False) # is resizable (x, y)
        topLevelErrorWindow._set_appearance_mode("dark")
        topLevelErrorWindow.title("Error") # title on the top

        font = ctk.CTkFont(family="Poppins",size=16) # default font for the popup-error
        imgError = ctk.CTkImage(dark_image=Image.open("./client/Image/error_icon.png"),size=(117,117))

        # popup-error mainFrame
        mainFrameError = ctk.CTkFrame(topLevelErrorWindow, width=SIZE_POPUP[0], height= SIZE_POPUP[1], bg_color=PALETTE["background"], fg_color=PALETTE["background"])
        mainFrameError.pack()

        # error icon 
        labelImgError = ctk.CTkLabel(mainFrameError,width=117,height=117,image=imgError, bg_color="transparent", fg_color="transparent",text="")
        labelImgError.place(x=301.5,y=59)

        # error message
        labelMsgError = ctk.CTkLabel(mainFrameError, width=293, height=24, font=font, text_color=PALETTE["text"], text=f"ERRORE: {msg}", bg_color="transparent", fg_color="transparent")
        labelMsgError.place(x=213,y=240)

        # button to close windowerror
        buttonClose = self._primaryButton(mainFrameError,168,48,"Chiudi",275.5,304,lambda: topLevelErrorWindow.destroy())

        
