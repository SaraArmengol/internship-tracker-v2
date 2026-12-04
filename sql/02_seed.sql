-- sample data (all made up)
-- run 01_schema.sql first
-- ids are written out so the mongodb data can use the same ones
USE internship_tracker;

INSERT INTO company (company_id, name, industry, city) VALUES
    (1,  'Brightpath Analytics', 'Technology',     'Atlanta'),
    (2,  'Northwind Health',     'Healthcare',     'Boston'),
    (3,  'Cobalt Financial',     'Finance',        'New York'),
    (4,  'Peachtree Logistics',  'Logistics',      'Atlanta'),
    (5,  'Lumen Robotics',       'Technology',     'Pittsburgh'),
    (6,  'Harborview Bank',      'Finance',        'Charlotte'),
    (7,  'Greenline Energy',     'Energy',         'Austin'),
    (8,  'Pixelforge Studios',   'Media',          'Los Angeles'),
    (9,  'Summit Retail Group',  'Retail',         'Chicago'),
    (10, 'Vertex Cloud',         'Technology',     'Seattle'),
    (11, 'Riverbend Insurance',  'Insurance',      'Atlanta'),
    (12, 'Atlas Aerospace',      'Aerospace',      'Huntsville'),
    (13, 'Quill Education',      'Education',      'Denver'),
    (14, 'Medley Foods',         'Consumer Goods', 'Minneapolis'),
    (15, 'Ironclad Security',    'Cybersecurity',  'Washington DC');

INSERT INTO skill (skill_id, name) VALUES
    (1, 'Python'), (2, 'SQL'), (3, 'Java'), (4, 'JavaScript'),
    (5, 'React'), (6, 'Excel'), (7, 'Tableau'), (8, 'C++'),
    (9, 'AWS'), (10, 'Machine Learning'), (11, 'Git'), (12, 'Communication');

-- NULL salary = not listed, NULL deadline = rolling
INSERT INTO posting (posting_id, company_id, title, location, salary_per_hour, deadline) VALUES
    (1,  1,  'Data Analyst Intern',               'Atlanta',       28.00, '2026-10-15'),
    (2,  1,  'Software Engineering Intern',       'Atlanta',       35.00, '2026-11-01'),
    (3,  2,  'Health Data Intern',                'Boston',        26.00, '2026-10-31'),
    (4,  2,  'IT Operations Intern',              'Remote',        22.00, NULL),
    (5,  3,  'Quantitative Analyst Intern',       'New York',      48.00, '2026-10-01'),
    (6,  3,  'Software Engineering Intern',       'New York',      45.00, '2026-10-20'),
    (7,  4,  'Supply Chain Analyst Intern',       'Atlanta',       24.00, '2026-11-15'),
    (8,  4,  'Operations Research Intern',        'Atlanta',       27.00, NULL),
    (9,  5,  'Robotics Software Intern',          'Pittsburgh',    38.00, '2026-10-10'),
    (10, 5,  'Machine Learning Intern',           'Pittsburgh',    42.00, '2026-11-01'),
    (11, 6,  'Risk Analyst Intern',               'Charlotte',     30.00, '2026-09-30'),
    (12, 6,  'Technology Analyst Intern',         'Charlotte',     31.00, '2026-10-15'),
    (13, 7,  'Data Science Intern',               'Austin',        34.00, '2026-11-30'),
    (14, 7,  'Grid Software Intern',              'Remote',        30.00, NULL),
    (15, 8,  'Frontend Developer Intern',         'Los Angeles',   32.00, '2026-10-25'),
    (16, 8,  'Game Tools Intern',                 'Los Angeles',   NULL,  '2026-12-15'),
    (17, 9,  'Business Intelligence Intern',      'Chicago',       25.00, '2026-11-10'),
    (18, 9,  'E-commerce Web Intern',             'Remote',        24.00, '2026-12-01'),
    (19, 10, 'Cloud Engineering Intern',          'Seattle',       46.00, '2026-10-05'),
    (20, 10, 'Backend Engineering Intern',        'Seattle',       47.00, '2026-10-20'),
    (21, 10, 'Data Engineering Intern',           'Remote',        44.00, '2026-12-20'),
    (22, 11, 'Actuarial Intern',                  'Atlanta',       27.00, '2026-11-01'),
    (23, 11, 'Database Developer Intern',         'Atlanta',       29.00, '2026-12-10'),
    (24, 12, 'Embedded Software Intern',          'Huntsville',    33.00, '2026-10-15'),
    (25, 12, 'Systems Engineering Intern',        'Huntsville',    31.00, '2026-11-20'),
    (26, 13, 'EdTech Full Stack Intern',          'Denver',        26.00, NULL),
    (27, 14, 'Marketing Analytics Intern',        'Minneapolis',   23.00, '2026-11-05'),
    (28, 15, 'Security Analyst Intern',           'Washington DC', 36.00, '2026-10-30'),
    (29, 15, 'Penetration Testing Intern',        'Remote',        37.00, '2026-12-31'),
    (30, 3,  'Investment Banking Analyst Intern', 'New York',      50.00, '2026-09-25');

INSERT INTO posting_skill (posting_id, skill_id) VALUES
    (1, 2), (1, 1), (1, 6), (1, 7),
    (2, 3), (2, 11), (2, 2),
    (3, 1), (3, 2), (3, 6),
    (4, 12), (4, 6),
    (5, 1), (5, 8), (5, 10),
    (6, 3), (6, 2), (6, 11),
    (7, 6), (7, 2), (7, 12),
    (8, 1), (8, 6),
    (9, 8), (9, 1), (9, 11),
    (10, 1), (10, 10), (10, 9),
    (11, 6), (11, 2), (11, 12),
    (12, 2), (12, 4), (12, 11),
    (13, 1), (13, 10), (13, 2),
    (14, 1), (14, 9), (14, 11),
    (15, 4), (15, 5), (15, 11),
    (16, 8), (16, 11),
    (17, 2), (17, 7), (17, 6),
    (18, 4), (18, 5),
    (19, 9), (19, 1), (19, 11),
    (20, 3), (20, 2), (20, 9),
    (21, 1), (21, 2), (21, 9),
    (22, 6), (22, 1),
    (23, 2), (23, 1),
    (24, 8), (24, 11),
    (25, 6), (25, 12),
    (26, 4), (26, 5), (26, 2),
    (27, 6), (27, 7), (27, 12),
    (28, 1), (28, 9), (28, 12),
    (29, 1), (29, 11),
    (30, 6), (30, 12);

-- 20 applications sept-dec. older ones mostly decided, newer ones still waiting
-- postings 4, 8, 14, 16, 17, 18, 25, 26, 27, 29 have no application (so i can still apply)
INSERT INTO application (application_id, posting_id, applied_on, status) VALUES
    (1,  30, '2026-09-03', 'Rejected'),
    (2,  11, '2026-09-08', 'Rejected'),
    (3,  5,  '2026-09-12', 'Rejected'),
    (4,  19, '2026-09-15', 'Offer'),
    (5,  9,  '2026-09-20', 'Rejected'),
    (6,  1,  '2026-09-24', 'Offer'),
    (7,  6,  '2026-09-29', 'Interview'),
    (8,  12, '2026-10-02', 'Rejected'),
    (9,  24, '2026-10-06', 'Applied'),
    (10, 15, '2026-10-10', 'Interview'),
    (11, 20, '2026-10-14', 'Rejected'),
    (12, 2,  '2026-10-18', 'Interview'),
    (13, 28, '2026-10-22', 'Applied'),
    (14, 3,  '2026-10-27', 'Rejected'),
    (15, 10, '2026-10-30', 'Interview'),
    (16, 7,  '2026-11-05', 'Applied'),
    (17, 22, '2026-11-10', 'Applied'),
    (18, 13, '2026-11-16', 'Interview'),
    (19, 23, '2026-11-23', 'Applied'),
    (20, 21, '2026-12-01', 'Applied');

-- interviews (only for applications that got to interviews)
-- 11 and 17 are upcoming
INSERT INTO interview (interview_id, application_id, scheduled_on, round_number, interview_type) VALUES
    (1,  2,  '2026-09-22', 1, 'Phone'),
    (2,  3,  '2026-09-25', 1, 'Phone'),
    (3,  3,  '2026-10-06', 2, 'Technical'),
    (4,  4,  '2026-09-29', 1, 'Phone'),
    (5,  4,  '2026-10-09', 2, 'Technical'),
    (6,  4,  '2026-10-20', 3, 'Behavioral'),
    (7,  5,  '2026-10-02', 1, 'Technical'),
    (8,  6,  '2026-10-07', 1, 'Phone'),
    (9,  6,  '2026-10-21', 2, 'Behavioral'),
    (10, 7,  '2026-10-13', 1, 'Phone'),
    (11, 7,  '2026-12-09', 2, 'Technical'),
    (12, 10, '2026-10-28', 1, 'Technical'),
    (13, 11, '2026-10-30', 1, 'Phone'),
    (14, 12, '2026-11-04', 1, 'Phone'),
    (15, 12, '2026-11-18', 2, 'Technical'),
    (16, 15, '2026-11-13', 1, 'Phone'),
    (17, 18, '2026-12-08', 1, 'Phone');
