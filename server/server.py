import socket as so, threading as th , random as rm, json as js, string  # socket and thread management
from comClientServer import Communication as com # manage the comunication between hosts
from cryptography.hazmat.primitives.asymmetric import rsa # cryptograph
from cryptography.hazmat.primitives import hashes,serialization # cryptography
from connSSHCont import tunnSSH as DB # manage connection between DB and server
import traceback

# ----------------------------------------------
#           application server file
# ----------------------------------------------

# class that define a connection thread
class Thread(th.Thread):
    
    def __init__(self,socketClient,keys:tuple):
        th.Thread.__init__(self)
        self.socketClient = socketClient # socket of the client that is used b the thread
        self.keys = keys # tuple formed by (PrivateKey, PublicKey)
        self.com = com() # used to comunicate to the client
    
    # function for generate code-room
    def _codeGenerator(self):
        N =10 #length of the code
        # chose k digits from uppercase and lowercase letter and numbers
        return ''.join(rm.choices(string.ascii_uppercase.join(string.ascii_lowercase) + string.digits, k=N))
    
    def run(self):
        # door exchange
        newSocket = so.socket(so.AF_INET,so.SOCK_STREAM)
        # tries to bind the new door with the address, idf the door is already used an exception will be rased and the port will be changed 
        while True:
            try:
                newPort = rm.randint(60000,61000) # generates new port
                newSocket.bind(("127.0.0.1",newPort))   
                break
            except Exception:
                pass

        # sends:
        # server's PublicKey to client
        # new port 
        # recives:
        # client's PublicKey
        self.com.send(self.socketClient,str(newPort).encode())
        self.com.sendPublicKey(self.socketClient,self.keys[1])
        self.publicKeyClient = self.com.recvPublicKey(self.socketClient)

        self.socketClient.close() #close the first connection

        newSocket.listen()

        self.socketClient, _ = newSocket.accept()
        
        # load session-data in a json
        # json format {"name": string, "codRoom": string}
        json = js.loads(self.com.recv(self.socketClient,self.keys[0]))
        if json["action"] == 0:
            publicKeyClientStr= self.publicKeyClient.public_bytes(
                                    encoding=serialization.Encoding.PEM,
                                    format=serialization.PublicFormat.SubjectPublicKeyInfo
                                )

            code = json["codRoom"] if json["codRoom"] else self._codeGenerator() #  check if the code room is given, if so use the one given, if not generates a code-room

            # call procedure and send session-data to DB
            try:
                DB.comDBCallProc(f"insert_userSession",(json['name'],code,json["ipAddress"],publicKeyClientStr.decode())) # calls a procedure that creates a user a session and a room if the code given is not alrealdy in the DB
                ids = DB.comDBGet(f"SELECT IDUser, IDRoom FROM 011_Session WHERE IPAddress = '{json['ipAddress']}';") # returns the id user and id room

                self.com.send(self.socketClient,f"{ids[0][0]}\/{ids[0][1]}".encode()) # sends a tuple with the ids
                self.com.send(self.socketClient,code.encode())
                if json["codRoom"]:
                    userInformation = DB.comDBGet(f"SELECT Nickname,IPAddress FROM 011_Session NATURAL JOIN 011_User WHERE IDRoom = {ids[0][1]} AND IDUser <> {ids[0][0]} ORDER BY IDUser")
                    userPublicKey = DB.comDBGet(f"SELECT PublicKey FROM 011_Session NATURAL JOIN 011_User WHERE IDRoom = {ids[0][1]} AND IDUser <> {ids[0][0]} ORDER BY IDUser")
                    snd = "**".join([j for i in userInformation for j in i])
                    self.com.sendEnc(self.socketClient,self.publicKeyClient,snd.encode())
                    self.com.send(self.socketClient,str(len(userPublicKey)).encode())
                    for i in userPublicKey: self.com.send(self.socketClient,i[0].encode())

                    for j,i in enumerate(userInformation):
                        sTemp = so.socket(so.AF_INET,so.SOCK_STREAM)

                        print(i[1])
                        sTemp.connect((i[1],19132))

                        snd = js.dumps({"action":1,"name":json['name'],"ipAddress":json["ipAddress"]})
                        self.com.sendEnc(sTemp,serialization.load_pem_public_key(userPublicKey[j][0].encode()),snd.encode())
                        self.com.send(sTemp,publicKeyClientStr)
                        sTemp.close()


            except Exception:
                print("cry about it")
                print(traceback.format_exc())
                self.com.send(self.socketClient,b"400") # procedure failed
            else:
                self.com.send(self.socketClient,b"200") # success
        elif json['action'] == -1:

            res = DB.comDBGet(f"SELECT IPAddress FROM 011_Session WHERE IDRoom = {json['IDRoom']}")
            for i in res:
                sTemp = so.socket(so.AF_INET,so.SOCK_STREAM)
                sTemp.connect((i[0],19132))

                snd = js.dumps({"action":0,"name":json['name']})
                self.com.send(sTemp,snd.encode())
                sTemp.close()


            DB.comDBSet(f"DELETE FROM 011_User WHERE IDUser = {json['IDUser']}")
            DB.comDBCallProc("delete_room",(json['IDRoom'],))

            sTemp = so.socket(so.AF_INET,so.SOCK_STREAM)
            sTemp.connect((json["IPAddress"],19132))

            snd = js.dumps({"action":-1})
            self.com.send(sTemp,snd.encode())
            sTemp.close()
        
        elif json["action"] == -2:

            res = DB.comDBGet(f"SELECT IPAddress FROM 011_Session WHERE IDRoom = {json['IDRoom']}")
            for i in res:
                sTemp = so.socket(so.AF_INET,so.SOCK_STREAM)
                sTemp.connect((i[0],19132))

                snd = js.dumps({"action":0,"name":json['name']})
                self.com.send(sTemp,snd.encode())
                sTemp.close()


            DB.comDBSet(f"DELETE FROM 011_User WHERE IDUser = {json['IDUser']}")
            DB.comDBCallProc("delete_room",(json['IDRoom'],))
            sTemp.close()

# keys generator function 
def generateKeys(exp : int, size : int) -> tuple:

    privateKey = rsa.generate_private_key( # generate private key
        public_exponent = exp,
        key_size = size
    )

    publicKey = privateKey.public_key() # generate public key

    return (privateKey, publicKey)

keys = generateKeys(65537,2048)

if __name__ == "__main__":
    DB.connect() # connects via ssh to contabile server
    DB.connDB() # connects to the DB
    DB.comDBSet("DELETE FROM 011_Session") # deletes all session that hasn't been closed
    DB.comDBSet("DELETE FROM 011_User")
    DB.comDBSet("DELETE FROM 011_Room")
    socketMain = so.socket(so.AF_INET,so.SOCK_STREAM)
    socketMain.bind(("127.0.0.1",30120))

    socketMain.listen()

    while True:
        socketClient, _ =  socketMain.accept()
        t = Thread(socketClient,keys)
        t.start()
