USE fruits;

-- Contrôles d'import (attendu : 25 et 4944)
SELECT COUNT(*) AS nb_classes FROM classes;
SELECT COUNT(*) AS nb_images FROM images_cluster;

-- Appels des routines
SELECT nb_images((SELECT label FROM classes LIMIT 1)) AS test_fonction;
CALL resume_cluster(0);

-- Taille des clusters et calories moyennes
SELECT i.cluster, COUNT(*) AS n_images, ROUND(AVG(c.calories_100g), 1) AS calories_moy
FROM images_cluster i JOIN classes c ON c.label = i.label
GROUP BY i.cluster ORDER BY n_images DESC;

-- Dispersion des familles dans les clusters
SELECT c.famille, COUNT(DISTINCT i.cluster) AS nb_clusters, COUNT(*) AS n_images
FROM images_cluster i JOIN classes c ON c.label = i.label
GROUP BY c.famille ORDER BY nb_clusters DESC;

-- Pureté de chaque cluster : part de la classe majoritaire
WITH comp AS (
  SELECT cluster, label, COUNT(*) AS n,
         ROW_NUMBER() OVER (PARTITION BY cluster ORDER BY COUNT(*) DESC) AS rk,
         SUM(COUNT(*)) OVER (PARTITION BY cluster) AS total
  FROM images_cluster GROUP BY cluster, label
)
SELECT cluster, label AS classe_majoritaire, n, total, ROUND(100 * n / total, 1) AS purete_pct
FROM comp WHERE rk = 1 ORDER BY purete_pct DESC;
