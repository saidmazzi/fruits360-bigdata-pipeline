CREATE DATABASE IF NOT EXISTS fruits CHARACTER SET utf8mb4;
USE fruits;

DROP TABLE IF EXISTS images_cluster;
DROP TABLE IF EXISTS classes;

CREATE TABLE classes (
  label          VARCHAR(100) PRIMARY KEY,
  famille        VARCHAR(50),
  calories_100g  INT
);

CREATE TABLE images_cluster (
  path     VARCHAR(255) PRIMARY KEY,
  label    VARCHAR(100) NOT NULL,
  cluster  INT NOT NULL,
  FOREIGN KEY (label) REFERENCES classes(label)
);
