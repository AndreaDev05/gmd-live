import socket as so, json as js, random as rm, cv2 as cv, numpy as np,sys # socket  management
from comClientServer import Communication as com # client-server communication management
from comBetClient import CommunicationUDP as comUDP # peer-to-peer communication mananagement
from cryptography.hazmat.primitives.asymmetric import rsa # cryptography
from cryptography.hazmat.primitives import serialization # cryptography

# --------------------------------------------
#         application client file
# --------------------------------------------

# client class
class ClientComunication:

    # object conctructor
    def __init__(self):
        self.keys = self.generateKeys(65537,2048)   #generate keys
        self.serverAddress = ("127.0.0.1",30120)    
        self.socket = None  #socket in use
        self.com = com()    # manage comunication TCP 
        self.comUDP = comUDP()  #manage comunication UDP
        self.getAddress()   #generates an IP address in local
    
    # function which returns a valid IP address
    # (only needed if the same machine)
    def getAddress(self):
        thirdByte = 1
        self.socketMsg= so.socket(so.AF_INET,so.SOCK_STREAM) 
        
        # trying to bind a socket
        # in case of duplicate address add 1 on the third byte
        
        # example:  127.0.1.1 --> 127.0.2.1
        # in fact, 127.0.0.0 addresses have a newtwork mask of 1 byte
        # (127.x.x.x/8)
        while True:
            try: 
                self.socketMsg.bind((f"127.0.{thirdByte}.1",19132))
                break
            except Exception:
                thirdByte += 1
                pass

        # if address found save this address
        self.address = f"127.0.{thirdByte}.1"
        
        # initializing dictionary
        # (this will save the users who joined the room)
        # it contains an array of tuple in this format (name,ipaddress,publicKey)
        
        self.userRoom = {"user":[]} 
         
        print("listening to: ",self.address)
        print(self.socketMsg)


    # function that creates a socket for listen incoming text messages
    def listenMsg(self):

        # socket for listen incoming messages
        self.socketMsg.listen()
        sTemp,_  = self.socketMsg.accept()

        # getting any possible action (room events and chat messages...)
        json = js.loads(self.com.recv(sTemp,self.keys[0]))

        # a user leave the rooom
        if json['action'] == 0:
            # updating the user list
            self.userRoom['user'] = list(filter(lambda x: x[0] != json['name'],self.userRoom['user']))
            return (json['action'],json['name'])

        # a user enters the room
        elif json['action'] == 1:
            # getting the new uers's public key (the client stores each client public key)
            publicKey = self.com.recv(sTemp,self.keys[0])
            # updating the user list
            self.userRoom['user'].append((json['name'],json['ipAddress'],serialization.load_pem_public_key(publicKey.encode())))
            return (json['action'],json['name'])
        
        # receive a message
        elif json['action'] == 2:
            return (json['action'],json["name"],json["msg"])
        
        #user leaves the room
        elif json['action'] == -1:
            return (-1,)
    
    # function which allows us to send a message
    def sendMsg(self,msg):
        # building the packet
        json = js.dumps({"action":2,"name":self.name,"msg":msg})
        
        # for every client in the dictionary connects to its known socket
        # and sends the message encrypted with its own key
        for i in self.userRoom['user']:
            sTemp = so.socket(so.AF_INET,so.SOCK_STREAM)
            sTemp.connect((i[1],19132))
            self.com.sendEnc(sTemp,i[2],json.encode())
            sTemp.close()

    # function that creates a socket for listen incoming cam-video 
    def listenCam(self):
        socketCam = so.socket(so.AF_INET,so.SOCK_DGRAM)

        # waits until the user has an ip address
        while not hasattr(self,"address"): pass
        
        socketCam.bind((self.address,7777))

        # obtaining json with the image sent
        recv = js.loads(self.comUDP.recvfrom(socketCam,self.keys[0]))

        #receices webcams image from other user's 
        if recv["action"] == 0:
            img = self.comUDP.recvfromImg(socketCam)

            img = cv.imdecode(np.frombuffer(img,dtype=np.uint8),cv.IMREAD_COLOR)
            return (0,recv["name"],img)
        
    # function which send the image captured by the webcam
    def sendCam(self,img,quality):
        # we decided to resize the image for two reasons:
        #   - can perfectly fit in the label (in fact we used the same size of the label)
        #   - faster trasmission and handling times
        frame = cv.resize(img, (386, 315))


        # encoding the image
        encoded, buffer = cv.imencode('.jpg', frame, [cv.IMWRITE_JPEG_QUALITY, quality])

        if len(buffer) > 65356:
                print("think about it")
        else:
            json = js.dumps({"action":0,"name":self.name})
            for i in self.userRoom['user']:
                sTemp = so.socket(so.AF_INET,so.SOCK_DGRAM)

                self.comUDP.sendto(sTemp,(i[1],7777),json.encode())
                self.comUDP.sendtoImg(sTemp,(i[1],7777),buffer)

    # keys generator function 
    def generateKeys(self,exp : int, size : int) -> tuple:

        privateKey = rsa.generate_private_key( # generate private key
            public_exponent = exp,
            key_size = size
        )

        publicKey = privateKey.public_key() # generate public key

        return (privateKey, publicKey)
    
    # function to create a connection
    def connect(self):
        self.socket = so.socket(so.AF_INET,so.SOCK_STREAM)
        self.socket.connect(self.serverAddress) # connects to the server

        newPort = int(self.com.recv(self.socket,self.keys[0])) # new port to the server side thread 
        publicKeyServer = self.com.recvPublicKey(self.socket) # public key of the server
        self.com.sendPublicKey(self.socket,self.keys[1]) # sends client's public key 

        self.socket.close()  # close priveous connection
        self.socket = so.socket(so.AF_INET,so.SOCK_STREAM)

        # tries to connect to the new port given by the server, it continuos to try to avoid errors due to the sarver being late to listen to the port
        while True:
            try:
                self.socket.connect((self.serverAddress[0],newPort))
                break
            except Exception:
                pass
        
        return publicKeyServer

    # function that create a connection in a room
    def connection(self,name,codRoom):
        retNames = []
        if not name :
            name = f"Guest-{rm.randint(100000,999999)}" # generate a random Guest name 

        publicKeyServer = self.connect()

        json = js.dumps({"action":0,"name":name,"codRoom":codRoom,"ipAddress":self.address}) # user name and code of a room where the user whant's to enter
        self.com.sendEnc(self.socket,publicKeyServer,json.encode()) # sends json to server

        # recive the idUser and idRoom generated and sent by server
        ids = self.com.recv(self.socket,self.keys[0]) 
        ids = ids.split("\/")   # separeitor

        # recive return code sent by server 
        codStanza = self.com.recv(self.socket,self.keys[0])
        
        if codRoom:
            otherUser = self.com.recv(self.socket,self.keys[0]) 
            otherUser = otherUser.split("**")   #separeitor
            nUser = self.com.recv(self.socket,self.keys[0])
            PublicKey = [self.com.recv(self.socket,self.keys[0]) for _ in range(int(nUser))]
            
            for i in range(0,len(otherUser),2):
                retNames.append(otherUser[i])
                self.userRoom['user'].append((otherUser[i],otherUser[i+1],serialization.load_pem_public_key(PublicKey[i//2].encode())))

        ret = self.com.recv(self.socket,self.keys[0])
        self.name = name
        return (ids[0],ids[1]),codStanza,len(self.userRoom['user'])+1,retNames,ret # (idUser,idRoom),,ret

    # function to leave the room
    def closeRoom(self,idUser,idRoom):
        json = js.dumps({"action":-2,"name":self.name,"IDUser":idUser,"IDRoom":idRoom}) 
        _ = self.connect()
        self.com.send(self.socket,json.encode())
        self.socket.close()


    # function that close the connection in a room
    def close(self,idUser,idRoom):
        json = js.dumps({"action":-1,"IPAddress": self.address,"IDUser":idUser,"name":self.name,"IDRoom":idRoom}) 
        _ = self.connect()
        self.com.send(self.socket,json.encode())
        self.socket.close()