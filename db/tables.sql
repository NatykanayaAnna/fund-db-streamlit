-- 1. Користувачі та ролі системи 
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    role VARCHAR(30) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    phone VARCHAR(20) UNIQUE,
    CONSTRAINT chk_users_role CHECK (role IN ('admin', 'logistician', 'accountant', 'coordinator'))
);

-- 2. Благодійники
CREATE TABLE donors (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    donor_type VARCHAR(20) NOT NULL,
    email VARCHAR(100) UNIQUE,
    phone VARCHAR(20) UNIQUE,
    created_at DATE NOT NULL DEFAULT CURRENT_DATE,
    CONSTRAINT chk_donors_type CHECK (donor_type IN ('individual', 'company'))
);

-- 3. Цільові збори фонду 
CREATE TABLE fundraising_campaigns (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    target_amount NUMERIC(12, 2) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    created_by INT NOT NULL,
    CONSTRAINT chk_campaigns_target_amount CHECK (target_amount > 0),
    CONSTRAINT chk_campaigns_dates CHECK (end_date IS NULL OR end_date >= start_date),
    CONSTRAINT chk_campaigns_status CHECK (status IN ('active', 'completed', 'paused')),
    CONSTRAINT fk_campaigns_user FOREIGN KEY (created_by) REFERENCES users(id)
);

-- 4. Пожертви
CREATE TABLE donations (
    id SERIAL PRIMARY KEY,
    donor_id INT NOT NULL,
    campaign_id INT,
    amount NUMERIC(12, 2) NOT NULL,
    donation_date DATE NOT NULL DEFAULT CURRENT_DATE,
    is_regular BOOLEAN NOT NULL DEFAULT FALSE,
    payment_method VARCHAR(50) NOT NULL,
    CONSTRAINT chk_donations_amount CHECK (amount > 0),
    CONSTRAINT fk_donations_donor FOREIGN KEY (donor_id) REFERENCES donors(id),
    CONSTRAINT fk_donations_campaign FOREIGN KEY (campaign_id) REFERENCES fundraising_campaigns(id)
);

-- 5. Постачальники
CREATE TABLE suppliers (
    id SERIAL PRIMARY KEY,
    company_name VARCHAR(150) NOT NULL,
    edrpou VARCHAR(20) NOT NULL UNIQUE,
    contact_person VARCHAR(100),
    phone VARCHAR(20) NOT NULL,
    email VARCHAR(100) UNIQUE
);

-- 6. Закупівлі
CREATE TABLE purchases (
    id SERIAL PRIMARY KEY,
    supplier_id INT NOT NULL,
    created_by INT NOT NULL,
    purchase_date DATE NOT NULL DEFAULT CURRENT_DATE,
    contract_number VARCHAR(50) NOT NULL UNIQUE,
    status VARCHAR(30) NOT NULL DEFAULT 'pending',
    CONSTRAINT chk_purchases_status CHECK (status IN ('paid', 'delivered', 'pending')),
    CONSTRAINT fk_purchases_supplier FOREIGN KEY (supplier_id) REFERENCES suppliers(id),
    CONSTRAINT fk_purchases_user FOREIGN KEY (created_by) REFERENCES users(id)
);

-- 7. фінансування закупівель із пожертв
CREATE TABLE donation_purchases (
    id SERIAL PRIMARY KEY,
    donation_id INT NOT NULL,
    purchase_id INT NOT NULL,
    allocated_amount NUMERIC(12, 2) NOT NULL,
    CONSTRAINT chk_donation_purchases_amount CHECK (allocated_amount > 0),
    CONSTRAINT fk_dp_donation FOREIGN KEY (donation_id) REFERENCES donations(id),
    CONSTRAINT fk_dp_purchase FOREIGN KEY (purchase_id) REFERENCES purchases(id)
);

-- 8. Спорядження
CREATE TABLE equipment (
    id SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    category VARCHAR(80) NOT NULL,
    unit_measure VARCHAR(20) NOT NULL,
    description TEXT
);

-- 9. Дрони
CREATE TABLE drones (
    id SERIAL PRIMARY KEY,
    model_name VARCHAR(150) NOT NULL,
    drone_type VARCHAR(50) NOT NULL,
    serial_number VARCHAR(100) NOT NULL UNIQUE,
    flight_range_km NUMERIC(6, 2),
    CONSTRAINT chk_drones_type CHECK (drone_type IN ('FPV', 'reconnaissance', 'bomber')),
    CONSTRAINT chk_drones_range CHECK (flight_range_km IS NULL OR flight_range_km > 0)
);

-- 10. Техніка
CREATE TABLE machinery (
    id SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    machinery_type VARCHAR(80) NOT NULL,
    serial_number VARCHAR(100) NOT NULL UNIQUE,
    year_of_manufacture INT,
    CONSTRAINT chk_machinery_year CHECK (year_of_manufacture IS NULL OR year_of_manufacture >= 1980)
);

-- 11. Проміжна таблиця: позиції закупівлі
CREATE TABLE purchase_items (
    id SERIAL PRIMARY KEY,
    purchase_id INT NOT NULL,
    equipment_id INT,
    drone_id INT,
    machinery_id INT,
    quantity INT NOT NULL,
    unit_price NUMERIC(12, 2) NOT NULL,
    CONSTRAINT chk_purchase_items_qty CHECK (quantity > 0),
    CONSTRAINT chk_purchase_items_price CHECK (unit_price > 0),
    CONSTRAINT chk_purchase_items_single_item CHECK (
        ((equipment_id IS NOT NULL)::INT +
         (drone_id IS NOT NULL)::INT +
         (machinery_id IS NOT NULL)::INT) = 1
    ),
    CONSTRAINT fk_pi_purchase FOREIGN KEY (purchase_id) REFERENCES purchases(id),
    CONSTRAINT fk_pi_equipment FOREIGN KEY (equipment_id) REFERENCES equipment(id),
    CONSTRAINT fk_pi_drone FOREIGN KEY (drone_id) REFERENCES drones(id),
    CONSTRAINT fk_pi_machinery FOREIGN KEY (machinery_id) REFERENCES machinery(id)
);

-- 12. Підрозділи армії
CREATE TABLE army_units (
    id SERIAL PRIMARY KEY,
    unit_code VARCHAR(50) NOT NULL UNIQUE,
    unit_name VARCHAR(150) NOT NULL,
    commander_name VARCHAR(100) NOT NULL,
    contact_phone VARCHAR(20) NOT NULL,
    direction VARCHAR(100)
);

-- 13. Відправлення
CREATE TABLE shipments (
    id SERIAL PRIMARY KEY,
    created_by INT NOT NULL,
    shipment_date DATE NOT NULL DEFAULT CURRENT_DATE,
    waybill_number VARCHAR(50) NOT NULL UNIQUE,
    status VARCHAR(30) NOT NULL DEFAULT 'formed',
    CONSTRAINT chk_shipments_status CHECK (status IN ('formed', 'in_transit', 'delivered')),
    CONSTRAINT fk_shipments_user FOREIGN KEY (created_by) REFERENCES users(id)
);

-- 14. Проміжна таблиця: позиції відправлення по підрозділах
CREATE TABLE shipment_items (
    id SERIAL PRIMARY KEY,
    shipment_id INT NOT NULL,
    unit_id INT NOT NULL,
    equipment_id INT,
    drone_id INT,
    machinery_id INT,
    quantity INT NOT NULL,
    CONSTRAINT chk_shipment_items_qty CHECK (quantity > 0),
    CONSTRAINT chk_shipment_items_single_item CHECK (
        ((equipment_id IS NOT NULL)::INT +
         (drone_id IS NOT NULL)::INT +
         (machinery_id IS NOT NULL)::INT) = 1
    ),
    CONSTRAINT fk_si_shipment FOREIGN KEY (shipment_id) REFERENCES shipments(id),
    CONSTRAINT fk_si_unit FOREIGN KEY (unit_id) REFERENCES army_units(id),
    CONSTRAINT fk_si_equipment FOREIGN KEY (equipment_id) REFERENCES equipment(id),
    CONSTRAINT fk_si_drone FOREIGN KEY (drone_id) REFERENCES drones(id),
    CONSTRAINT fk_si_machinery FOREIGN KEY (machinery_id) REFERENCES machinery(id)
);

-- 15. Звіти про отримання та використання
CREATE TABLE reports (
    id SERIAL PRIMARY KEY,
    shipment_id INT NOT NULL,
    unit_id INT NOT NULL,
    equipment_id INT,
    drone_id INT,
    machinery_id INT,
    report_date DATE NOT NULL DEFAULT CURRENT_DATE,
    usage_status VARCHAR(50) NOT NULL,
    usage_details TEXT NOT NULL,
    CONSTRAINT chk_reports_status CHECK (usage_status IN ('in_use', 'damaged', 'destroyed', 'reserve')),
    CONSTRAINT chk_reports_single_item CHECK (
        ((equipment_id IS NOT NULL)::INT +
         (drone_id IS NOT NULL)::INT +
         (machinery_id IS NOT NULL)::INT) = 1
    ),
    CONSTRAINT fk_reports_shipment FOREIGN KEY (shipment_id) REFERENCES shipments(id),
    CONSTRAINT fk_reports_unit FOREIGN KEY (unit_id) REFERENCES army_units(id),
    CONSTRAINT fk_reports_equipment FOREIGN KEY (equipment_id) REFERENCES equipment(id),
    CONSTRAINT fk_reports_drone FOREIGN KEY (drone_id) REFERENCES drones(id),
    CONSTRAINT fk_reports_machinery FOREIGN KEY (machinery_id) REFERENCES machinery(id)
);

-- Індекси для оптимізації запитів
CREATE INDEX idx_donations_date ON donations(donation_date);
CREATE INDEX idx_donations_type ON donations(is_regular);
CREATE INDEX idx_purchases_date ON purchases(purchase_date);
CREATE INDEX idx_shipments_date ON shipments(shipment_date);
CREATE INDEX idx_shipment_items_unit ON shipment_items(unit_id);
CREATE INDEX idx_reports_date ON reports(report_date);