DROP PROCEDURE IF EXISTS insert_userSession;

DELIMITER $$

CREATE PROCEDURE insert_userSession(nickname tinytext,code tinytext,IPAddress tinytext,PublicKey text)
BEGIN
  INSERT INTO 011_User(nickname) VALUES (nickname);
  SELECT LAST_INSERT_ID() INTO @ID FROM 011_User LIMIT 1;
  SELECT IDRoom INTO @IDRoom FROM 011_Room WHERE code = code;
  IF (@IDRoom IS NOT NULL) 
  THEN
    INSERT INTO 011_Session VALUES (@ID,@IDRoom,IPAddress,PublicKey);
  ELSE
    CALL crea_stanza(code);
    SELECT LAST_INSERT_ID() INTO @IDRoom FROM 011_Room;
    INSERT INTO 011_Session VALUES (@ID,@IDRoom,IPAddress,PublicKey);
  END IF;
  SELECT @ID := NULL, @IDRoom := NULL;
END $$

DELIMITER ;


DROP PROCEDURE IF EXISTS delete_room;

DELIMITER $$

CREATE PROCEDURE delete_room(idRoom int)
BEGIN
  IF NOT EXISTS (SELECT * FROM 011_Session WHERE IDRoom = idRoom)
  THEN
    DELETE FROM 011_Room WHERE IDRoom = idRoom;
  END IF;
END $$

DELIMITER ;

CALL insert_userSession("prova","abcd","1.1.1.1","bomber")