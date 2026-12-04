-- run this once in workbench as root
-- change CHANGE_ME to your password in workbench (dont save it in the file)
CREATE DATABASE IF NOT EXISTS internship_tracker
  CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;

-- user for the app, only has access to this database
CREATE USER 'tracker_app'@'localhost' IDENTIFIED BY 'CHANGE_ME';
GRANT ALL PRIVILEGES ON internship_tracker.* TO 'tracker_app'@'localhost';
