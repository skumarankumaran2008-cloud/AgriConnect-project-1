-- Optional sample data for AgriConnect (Farmer Job Portal)
-- Safe fictional records only — NO real personal details or real passwords.
-- Run database/schema.sql first. Because password_hash values below are
-- placeholders, register real test accounts through the web app and create
-- the admin account with: python create_admin.py

USE farmer_job_portal;

INSERT INTO farmers (name, phone, location, password_hash, is_active) VALUES
('Sample Farmer One', '9000000001', 'Sample Village', 'SAMPLE_HASH_REGISTER_VIA_APP', 1),
('Sample Farmer Two', '9000000002', 'Demo Town', 'SAMPLE_HASH_REGISTER_VIA_APP', 1);

INSERT INTO workers (name, phone, location, password_hash, is_active) VALUES
('Sample Worker One', '9000000101', 'Sample Village', 'SAMPLE_HASH_REGISTER_VIA_APP', 1),
('Sample Worker Two', '9000000102', 'Demo Town', 'SAMPLE_HASH_REGISTER_VIA_APP', 1);

INSERT INTO jobs (farmer_id, title, location, salary, job_date, workers_needed, description, status) VALUES
(1, 'Harvesting Help Needed', 'Sample Village', 550.00, DATE_ADD(CURDATE(), INTERVAL 7 DAY), 3, 'Daily seasonal harvesting work (sample entry).', 'open'),
(2, 'Irrigation & Field Prep', 'Demo Town', 600.00, DATE_ADD(CURDATE(), INTERVAL 10 DAY), 2, 'Morning field preparation and watering (sample entry).', 'open');

INSERT INTO applications (job_id, worker_id, status) VALUES
(1, 1, 'pending'),
(2, 2, 'accepted');
