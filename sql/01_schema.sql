-- tables for the internship tracker
-- drops them first so i can run it again (deletes the data!)
USE internship_tracker;

DROP TABLE IF EXISTS interview;
DROP TABLE IF EXISTS application;
DROP TABLE IF EXISTS posting_skill;
DROP TABLE IF EXISTS skill;
DROP TABLE IF EXISTS posting;
DROP TABLE IF EXISTS company;

-- companies
CREATE TABLE company (
    company_id  INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL UNIQUE,
    industry    VARCHAR(50)  NOT NULL,
    city        VARCHAR(50)  NOT NULL
);

-- postings, each one belongs to a company
CREATE TABLE posting (
    posting_id      INT AUTO_INCREMENT PRIMARY KEY,
    company_id      INT          NOT NULL,
    title           VARCHAR(100) NOT NULL,
    location        VARCHAR(50)  NOT NULL,
    salary_per_hour DECIMAL(6,2) NULL,          -- NULL = not listed
    deadline        DATE         NULL,          -- NULL = rolling
    CONSTRAINT fk_posting_company FOREIGN KEY (company_id)
        REFERENCES company (company_id),        -- cant delete a company with postings
    CONSTRAINT chk_posting_salary CHECK (salary_per_hour >= 0)
);

-- skills (python, sql...)
CREATE TABLE skill (
    skill_id INT AUTO_INCREMENT PRIMARY KEY,
    name     VARCHAR(50) NOT NULL UNIQUE
);

-- which skills each posting asks for (many to many)
CREATE TABLE posting_skill (
    posting_id INT NOT NULL,
    skill_id   INT NOT NULL,
    PRIMARY KEY (posting_id, skill_id),
    CONSTRAINT fk_ps_posting FOREIGN KEY (posting_id)
        REFERENCES posting (posting_id) ON DELETE CASCADE,
    CONSTRAINT fk_ps_skill FOREIGN KEY (skill_id)
        REFERENCES skill (skill_id) ON DELETE CASCADE
);

-- my applications, only one per posting
CREATE TABLE application (
    application_id INT AUTO_INCREMENT PRIMARY KEY,
    posting_id     INT  NOT NULL UNIQUE,
    applied_on     DATE NOT NULL DEFAULT (CURRENT_DATE),
    status         ENUM('Applied', 'Interview', 'Offer', 'Rejected')
                   NOT NULL DEFAULT 'Applied',
    CONSTRAINT fk_application_posting FOREIGN KEY (posting_id)
        REFERENCES posting (posting_id)         -- cant delete a posting i applied to
);

-- interview rounds for an application
CREATE TABLE interview (
    interview_id   INT AUTO_INCREMENT PRIMARY KEY,
    application_id INT     NOT NULL,
    scheduled_on   DATE    NOT NULL,
    round_number   TINYINT NOT NULL,
    interview_type ENUM('Phone', 'Technical', 'Behavioral') NOT NULL,
    CONSTRAINT fk_interview_application FOREIGN KEY (application_id)
        REFERENCES application (application_id) ON DELETE CASCADE,
    CONSTRAINT uq_interview_round UNIQUE (application_id, round_number),
    CONSTRAINT chk_interview_round CHECK (round_number >= 1)
);

-- index to make the date filter faster
CREATE INDEX idx_application_applied_on ON application (applied_on);
