CREATE DATABASE IF NOT EXISTS ai_career_platform;
USE ai_career_platform;

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(180) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('student', 'admin') NOT NULL DEFAULT 'student',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_users_email (email)
);

CREATE TABLE IF NOT EXISTS resume_reports (
  id INT AUTO_INCREMENT PRIMARY KEY,
  student_id INT NOT NULL,
  file_name VARCHAR(255) NOT NULL,
  target_role VARCHAR(120) NOT NULL,
  resume_score FLOAT NOT NULL,
  ats_score FLOAT NOT NULL,
  role_match FLOAT NOT NULL,
  summary TEXT NOT NULL,
  skills JSON NOT NULL,
  gaps JSON NOT NULL,
  suggestions JSON NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_resume_student FOREIGN KEY (student_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS interview_sessions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  student_id INT NOT NULL,
  mode ENUM('resume', 'topic') NOT NULL,
  role VARCHAR(120) NOT NULL,
  topic VARCHAR(120),
  difficulty VARCHAR(40) NOT NULL,
  status VARCHAR(40) NOT NULL DEFAULT 'scheduled',
  score FLOAT NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_interview_student FOREIGN KEY (student_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS interview_answers (
  id INT AUTO_INCREMENT PRIMARY KEY,
  session_id INT NOT NULL,
  question TEXT NOT NULL,
  answer TEXT NOT NULL,
  score FLOAT NOT NULL,
  evaluation JSON NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_answer_session FOREIGN KEY (session_id) REFERENCES interview_sessions(id)
);

CREATE TABLE IF NOT EXISTS violation_events (
  id INT AUTO_INCREMENT PRIMARY KEY,
  session_id INT NOT NULL,
  violation_type VARCHAR(80) NOT NULL,
  severity ENUM('low', 'medium', 'high') NOT NULL DEFAULT 'medium',
  details TEXT NOT NULL,
  timestamp_ms INT NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_violation_session FOREIGN KEY (session_id) REFERENCES interview_sessions(id)
);

CREATE TABLE IF NOT EXISTS learning_roadmaps (
  id INT AUTO_INCREMENT PRIMARY KEY,
  student_id INT NOT NULL,
  target_role VARCHAR(120) NOT NULL,
  gaps JSON NOT NULL,
  weekly_plan JSON NOT NULL,
  projects JSON NOT NULL,
  certifications JSON NOT NULL,
  progress_percent FLOAT NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_roadmap_student FOREIGN KEY (student_id) REFERENCES users(id)
);

INSERT INTO users (full_name, email, password_hash, role)
VALUES
  ('Demo Student', 'student@example.com', '$2b$12$replace_with_bcrypt_hash', 'student'),
  ('Demo Admin', 'admin@example.com', '$2b$12$replace_with_bcrypt_hash', 'admin')
ON DUPLICATE KEY UPDATE email = VALUES(email);
