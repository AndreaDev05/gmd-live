import socket as so, base64 # socket management
from cryptography.hazmat.primitives.asymmetric import rsa,padding  # cryptography
from cryptography.hazmat.primitives import hashes,serialization # cryptography

# ---------------------------------------------------------------
    # communication management between client file
# ---------------------------------------------------------------


# class that define a buffer for communication 
class Buffer: 
    
    def __init__(self):
        self.s = b''
    
    def add(self,s:bytes):  # add item in the buffer
        self.s = s

    def getBuffer(self) -> bytes:  #  get the content of the buffer
        try:
            return self.s
        except Exception:
            return b''

    def __str__(self) -> str: #prints the content of the buffer
        print(self.s)

class CommunicationUDP:
    def __init__(self):
        self.SIZE_WINDOW = 65536*2
        self.buffer = Buffer() # buffer for communication 

    def _sendtoBodyMsg(self,socket:so.socket,ipAddress:tuple,msg:bytes) -> None: # function that send a bodyMessage 
        socket.sendto(msg+b"--%--",ipAddress)

    def _recvfromBodyMsg(self,socket:so.socket) -> bytes: # function that receive a bodyMessage 
        msg = self.buffer.getBuffer()
        
        if b"--%--" in msg:     #check if the massage from the buffer has the separator, if so it returns it without the last five characters which are the separator itself
            ret = msg[:msg.index(b"--%--")]
            self.buffer.add(msg[(msg.index(b"--%--")+5):])
            return ret

        while True:
            recv,_ = socket.recvfrom(self.SIZE_WINDOW)
            msg = msg + recv     #receives a message and continue to appends it to the and of msg until msg conteins the separator in that case if there's something after the separator it is stored in the buffer and than the function returns the messagge before the separator 

            if b"--%--" in msg:
                ret = msg[:msg.index(b"--%--")]
                self.buffer.add(msg[(msg.index(b"--%--")+5):])
                return ret

    def sendtoEnc(self,socket:so.socket,publicKey:rsa.RSAPublicKey,ipAddress:tuple,msg:bytes) -> None: # function that send a encrypted message 
        msgEnc = publicKey.encrypt(
            msg,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )

        self.sendto(socket,ipAddress,msgEnc)

    def sendto(self,socket:so.socket,ipAddress:tuple,msg:bytes) -> None: # function that send a generic message 
        self._sendtoBodyMsg(socket,ipAddress,msg)
        
    def recvfrom(self,socket:so.socket,privateKey:rsa.RSAPrivateNumbers) -> str: # function that receive a generic(without encryption) or encrypted messagge
        msg = self._recvfromBodyMsg(socket)

        #it tries to decrypt, if an error occures than the message was not encrypted and the massagge is return as it was received
        try:    
            msg = privateKey.decrypt(           
                msg,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )  
            )
        except Exception:
            pass
        
        return msg.decode()

    
    def sendtoImg(self,socket:so.socket,addr:tuple,img:bytes): # function that sends images
        msg = base64.b64encode(img)
        self.sendto(socket,addr,msg)

    
    def recvfromImg(self,socket:so.socket):  # function that receive images
        ret = self.recvfrom(socket,None)
        return base64.b64decode(ret.encode()+b'===') 