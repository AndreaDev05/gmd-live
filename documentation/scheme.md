# DATABASE DOCUMENTATION


## SCHEME
``` 
  User     ( _IDUser_ : int , Nickname : tinytext)
 Session   (_IDUser_* , IDRoom* , IPAddress : tinytext , PublicKey : tinytext)
  Room     (_IDRoom_ : int , Codice : tinytext)
```

## INTEGRITY COSTRAINTS
```
 Session.IDUser ⟶ User.IDUser
 Session.IDRoom ⟶ Room.IDRoom
```

## PROCEDURES
```
 
 
```