USE fruits;
DROP FUNCTION IF EXISTS nb_images;
DROP PROCEDURE IF EXISTS resume_cluster;

DELIMITER //
-- Nombre d'images d'une classe
CREATE FUNCTION nb_images(p_label VARCHAR(100)) RETURNS INT
READS SQL DATA
BEGIN
  DECLARE n INT;
  SELECT COUNT(*) INTO n FROM images_cluster WHERE label = p_label;
  RETURN n;
END//

-- Composition d'un cluster K-means par classe réelle
CREATE PROCEDURE resume_cluster(IN p_cluster INT)
BEGIN
  SELECT label, COUNT(*) AS n
  FROM images_cluster
  WHERE cluster = p_cluster
  GROUP BY label
  ORDER BY n DESC;
END//
DELIMITER ;
