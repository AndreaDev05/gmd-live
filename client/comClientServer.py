import socket as so, base64 # socket management
from cryptography.hazmat.primitives.asymmetric import rsa,padding  # cryptography
from cryptography.hazmat.primitives import hashes,serialization # cryptography

# ---------------------------------------------------------------
    # communication management between client and server file
# ---------------------------------------------------------------


# class that define a buffer to store message during the comunication between client and server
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

# class that define the communication between client and server 
class Communication:
    def __init__(self):
        self.SIZE_WINDOW = 512 
        self.buffer = Buffer() # buffer for communication 

    def _sendBodyMsg(self,socket:so.socket,msg:bytes) -> None: # function that send a bodyMessage 
        socket.send(msg+b"--%--")

    def _recvBodyMsg(self,socket:so.socket) -> bytes: # function that receive a bodyMessage 
        msg = self.buffer.getBuffer()
        
        if b"--%--" in msg:     #check if the massage from the buffer has the separator, if so it returns it without the last five characters which are the separator itself
            ret = msg[:msg.index(b"--%--")]
            self.buffer.add(msg[(msg.index(b"--%--")+5):])
            return ret

        while True:
            msg = msg + socket.recv(self.SIZE_WINDOW)       #receives a message and continue to appends it to the and of msg until msg conteins the separator in that case if there's something after the separator it is stored in the buffer and than the function returns the messagge before the separator 
            if b"--%--" in msg:
                ret = msg[:msg.index(b"--%--")]
                self.buffer.add(msg[(msg.index(b"--%--")+5):])
                return ret

    def sendEnc(self,socket:so.socket,publicKey:rsa.RSAPublicKey,msg:bytes) -> None: # function that send a encrypted message 
        msgEnc = publicKey.encrypt(
            msg,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )

        self.send(socket,msgEnc)

    def send(self,socket:so.socket,msg:bytes) -> None: # function that send a generic message 
        self._sendBodyMsg(socket,msg)

    def sendPublicKey(self,socket:so.socket,publicKey:rsa.RSAPublicKey) -> None: # function that send own public key to one host
        publicKeyBytes = publicKey.public_bytes(
                        encoding=serialization.Encoding.PEM,
                        format=serialization.PublicFormat.SubjectPublicKeyInfo
                
                    )

        self.send(socket,publicKeyBytes)
        

    def recv(self,socket:so.socket,privateKey:rsa.RSAPrivateNumbers) -> str: # function that receive a generic(without encryption) or encrypted messagge
        msg = self._recvBodyMsg(socket)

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

    
    def recvPublicKey(self,socket:so.socket) -> rsa.RSAPublicNumbers: # function that receive a host's public key
        key = self._recvBodyMsg(socket)
        return serialization.load_pem_public_key(key)

    
    def sendImg(self,socket:so.socket,img:bytes): # function that sends images
        msg = base64.b64encode(img)
        self.send(socket,msg)

    
    def recvImg(self,socket:so.socket):  # function that receive images
        ret = self.recv(socket,None)
        return base64.b64decode(ret.encode()+b'===') 