SET DEFINE OFF

-- ---------------------------------------------------------------------
-- 0. CLEAR (children first)
-- ---------------------------------------------------------------------
DELETE FROM Tracking;
DELETE FROM Special_Shipments;
DELETE FROM Return_Orders;
DELETE FROM Billing;
DELETE FROM Customer_Order;
DELETE FROM Package_Specs;
DELETE FROM Employee;
DELETE FROM Warehouse;
DELETE FROM Transportation;
DELETE FROM Customer;

-- 1. WAREHOUSES
INSERT INTO Warehouse (warehouse_id, warehouse_name, warehouse_address, capacity)
VALUES (1, 'Hartford Hub', '100 Depot Rd, Hartford, CT 06103', 4);
INSERT INTO Warehouse (warehouse_id, warehouse_name, warehouse_address, capacity)
VALUES (2, 'Boston Hub', '55 Harbor Way, Boston, MA 02110', 3);
INSERT INTO Warehouse (warehouse_id, warehouse_name, warehouse_address, capacity)
VALUES (3, 'New York Hub', '700 Freight Ave, New York, NY 10001', 6);

-- 2. EMPLOYEES
INSERT INTO Employee (employee_id, employee_name, email, password_hash, job_role, is_active, warehouse_id)
VALUES (1, 'Dana Reyes', 'dana.reyes@pdms.example.com', 'pbkdf2:sha1:1000000$gO9wkH9DIT4sztFe$a388713ebbf7f4a620a20bc4c38bfbeb4d7b0c49', 'CLERK', 'Y', 1);
INSERT INTO Employee (employee_id, employee_name, email, password_hash, job_role, is_active, warehouse_id)
VALUES (2, 'Sam Okafor', 'sam.okafor@pdms.example.com', 'pbkdf2:sha1:1000000$AM6PnTUeJ4EYoM0t$5d96b11da4cbba220213d67e05469e7a5d9a0717', 'HANDLER', 'Y', 2);
INSERT INTO Employee (employee_id, employee_name, email, password_hash, job_role, is_active, warehouse_id)
VALUES (3, 'Priya Nair', 'priya.nair@pdms.example.com', 'pbkdf2:sha1:1000000$DnsTrGw3tN6zjkc1$2aa15e27a2c393f0cdaa3652d3ddef820278e032', 'SUPERVISOR', 'Y', 3);
INSERT INTO Employee (employee_id, employee_name, email, password_hash, job_role, is_active, warehouse_id)
VALUES (4, 'Leo Kim', 'leo.kim@pdms.example.com', 'pbkdf2:sha1:1000000$j52tcFNmaFseEpco$d6f7e5ee9ce5d5419e9a0899c4d119d5a3ae6916', 'CLERK', 'Y', 1);
INSERT INTO Employee (employee_id, employee_name, email, password_hash, job_role, is_active, warehouse_id)
VALUES (5, 'Mia Torres', 'mia.torres@pdms.example.com', 'pbkdf2:sha1:1000000$RR7H8LmeYHQ5WyMl$00a17af2d787198dd4958b51351fe988aecc4ede', 'CLERK', 'N', 2);

-- 3. CUSTOMERS
INSERT INTO Customer (customer_id, customer_name, email, password_hash, street_address, phone_number, city, state_name, zip_code, customer_type, created_at)
VALUES (1, 'Alice Johnson', 'alice.johnson@example.com', 'pbkdf2:sha1:1000000$H2VpEdQNwFN9r73p$bb484ef6f0c34e61ac8d52a8e052facd4b36104d', '12 Oak Ave', '860-555-0111', 'Storrs', 'CT', '06268', 'INFREQUENT', TIMESTAMP '2026-09-02 10:15:00');
INSERT INTO Customer (customer_id, customer_name, email, password_hash, street_address, phone_number, city, state_name, zip_code, customer_type, created_at)
VALUES (2, 'Bob Martinez', 'bob.martinez@example.com', 'pbkdf2:sha1:1000000$dlWbXbzJdXTPQyCA$7d18e318943f91c8c7fc05111de8bfeb76b6c61c', '88 Main St', '860-555-0112', 'Hartford', 'CT', '06103', 'REGULAR', TIMESTAMP '2026-09-14 16:40:00');
INSERT INTO Customer (customer_id, customer_name, email, password_hash, street_address, phone_number, city, state_name, zip_code, customer_type, created_at)
VALUES (3, 'Carla Nguyen', 'carla.nguyen@example.com', 'pbkdf2:sha1:1000000$fuyR1E60uS7ZR0mK$886847d11fd93d46dc436bd3551c63c713b5ad13', '5 Elm St', NULL, 'Newark', 'NJ', '07102', 'REGULAR', TIMESTAMP '2026-10-01 09:05:00');
INSERT INTO Customer (customer_id, customer_name, email, password_hash, street_address, phone_number, city, state_name, zip_code, customer_type, created_at)
VALUES (4, 'Dev Patel', 'dev.patel@example.com', 'pbkdf2:sha1:1000000$UyK8CuMuDWRMexqa$33a560b8781fa428c4490daf63aa1eb70024c1e5', '9 Pine Rd', '401-555-0114', 'Providence', 'RI', '02903', 'INFREQUENT', TIMESTAMP '2026-10-12 13:30:00');
INSERT INTO Customer (customer_id, customer_name, email, password_hash, street_address, phone_number, city, state_name, zip_code, customer_type, created_at)
VALUES (5, 'Erin Walsh', 'erin.walsh@example.com', 'pbkdf2:sha1:1000000$CGYuM2xy6fg77aFv$70991cab1ac21cae329ab9a74e4b60d126839c38', '31 Bay St', '212-555-0115', 'Newark', 'NJ', '07105', 'REGULAR', TIMESTAMP '2026-10-20 11:00:00');
INSERT INTO Customer (customer_id, customer_name, email, password_hash, street_address, phone_number, city, state_name, zip_code, customer_type, created_at)
VALUES (6, 'Frank Ibarra', 'frank.ibarra@example.com', 'pbkdf2:sha1:1000000$nHZtjfZwJn2zZ3CL$04ab34d0152026bf99453806827cb47bc6ac5f86', '260 River Rd', '617-555-0116', 'Providence', 'RI', '02904', 'INFREQUENT', TIMESTAMP '2026-11-03 08:45:00');

-- 4. VEHICLES
INSERT INTO Transportation (transport_id, shipment_type, carrier_name, vehicle_number)
VALUES (1, 'TRUCK', 'Ground Freight Co', 'TRK-4410');
INSERT INTO Transportation (transport_id, shipment_type, carrier_name, vehicle_number)
VALUES (2, 'PLANE', 'SkyCargo', 'AIR-210');
INSERT INTO Transportation (transport_id, shipment_type, carrier_name, vehicle_number)
VALUES (3, 'TRUCK', 'Ground Freight Co', 'TRK-5521');
INSERT INTO Transportation (transport_id, shipment_type, carrier_name, vehicle_number)
VALUES (4, 'TRAIN', 'RailLink', 'RL-77');

-- 5. PACKAGES
INSERT INTO Package_Specs (package_id, package_size, weight_lbs)
VALUES (1, 'MEDIUM', 12.5);
INSERT INTO Package_Specs (package_id, package_size, weight_lbs)
VALUES (2, 'SMALL', 2.0);
INSERT INTO Package_Specs (package_id, package_size, weight_lbs)
VALUES (3, 'MEDIUM', 6.0);
INSERT INTO Package_Specs (package_id, package_size, weight_lbs)
VALUES (4, 'SMALL', 3.2);
INSERT INTO Package_Specs (package_id, package_size, weight_lbs)
VALUES (5, 'MEDIUM', 4.1);
INSERT INTO Package_Specs (package_id, package_size, weight_lbs)
VALUES (6, 'LARGE', 25.0);
INSERT INTO Package_Specs (package_id, package_size, weight_lbs)
VALUES (7, 'SMALL', 1.0);
INSERT INTO Package_Specs (package_id, package_size, weight_lbs)
VALUES (8, 'OVERSIZE', 48.0);
INSERT INTO Package_Specs (package_id, package_size, weight_lbs)
VALUES (9, 'SMALL', 0.8);
INSERT INTO Package_Specs (package_id, package_size, weight_lbs)
VALUES (10, 'MEDIUM', 7.5);
INSERT INTO Package_Specs (package_id, package_size, weight_lbs)
VALUES (11, 'LARGE', 18.0);

-- 6. ORDERS
INSERT INTO Customer_Order (order_id, order_date, delivery_date, customer_id, package_id)
VALUES (1, DATE '2026-11-16', NULL, 1, 1);
INSERT INTO Customer_Order (order_id, order_date, delivery_date, customer_id, package_id)
VALUES (2, DATE '2026-11-17', NULL, 2, 2);
INSERT INTO Customer_Order (order_id, order_date, delivery_date, customer_id, package_id)
VALUES (3, DATE '2026-11-15', NULL, 1, 3);
INSERT INTO Customer_Order (order_id, order_date, delivery_date, customer_id, package_id)
VALUES (4, DATE '2026-11-16', NULL, 4, 4);
INSERT INTO Customer_Order (order_id, order_date, delivery_date, customer_id, package_id)
VALUES (5, DATE '2026-11-10', DATE '2026-11-12', 3, 5);
INSERT INTO Customer_Order (order_id, order_date, delivery_date, customer_id, package_id)
VALUES (6, DATE '2026-11-08', DATE '2026-11-13', 5, 6);
INSERT INTO Customer_Order (order_id, order_date, delivery_date, customer_id, package_id)
VALUES (7, DATE '2026-11-09', DATE '2026-11-11', 2, 7);
INSERT INTO Customer_Order (order_id, order_date, delivery_date, customer_id, package_id)
VALUES (8, DATE '2026-11-14', NULL, 6, 8);
INSERT INTO Customer_Order (order_id, order_date, delivery_date, customer_id, package_id)
VALUES (9, DATE '2026-11-18', NULL, 1, 9);
INSERT INTO Customer_Order (order_id, order_date, delivery_date, customer_id, package_id)
VALUES (10, DATE '2026-11-14', NULL, 6, 10);
INSERT INTO Customer_Order (order_id, order_date, delivery_date, customer_id, package_id)
VALUES (11, DATE '2026-10-27', DATE '2026-10-30', 1, 11);

-- 7. BILLING (one bill per order; prepaid = someone else already paid)
INSERT INTO Billing (billing_id, billing_type, prepaid, card_last4, amount, billing_date, payment_status, customer_id, order_id)
VALUES (1, 'MONTHLY', 'N', NULL, 25.0, DATE '2026-11-16', 'PENDING', 1, 1);
INSERT INTO Billing (billing_id, billing_type, prepaid, card_last4, amount, billing_date, payment_status, customer_id, order_id)
VALUES (2, 'CREDIT_CARD', 'N', '4242', 15.0, DATE '2026-11-17', 'PAID', 2, 2);
INSERT INTO Billing (billing_id, billing_type, prepaid, card_last4, amount, billing_date, payment_status, customer_id, order_id)
VALUES (3, 'MONTHLY', 'N', NULL, 8.0, DATE '2026-11-15', 'PENDING', 1, 3);
INSERT INTO Billing (billing_id, billing_type, prepaid, card_last4, amount, billing_date, payment_status, customer_id, order_id)
VALUES (4, 'MONTHLY', 'N', NULL, 15.0, DATE '2026-11-16', 'PENDING', 4, 4);
INSERT INTO Billing (billing_id, billing_type, prepaid, card_last4, amount, billing_date, payment_status, customer_id, order_id)
VALUES (5, 'CREDIT_CARD', 'Y', '1234', 8.0, DATE '2026-11-10', 'PAID', 3, 5);
INSERT INTO Billing (billing_id, billing_type, prepaid, card_last4, amount, billing_date, payment_status, customer_id, order_id)
VALUES (6, 'CREDIT_CARD', 'N', '1881', 48.0, DATE '2026-11-08', 'PAID', 5, 6);
INSERT INTO Billing (billing_id, billing_type, prepaid, card_last4, amount, billing_date, payment_status, customer_id, order_id)
VALUES (7, 'CREDIT_CARD', 'N', '4242', 8.0, DATE '2026-11-09', 'REFUNDED', 2, 7);
INSERT INTO Billing (billing_id, billing_type, prepaid, card_last4, amount, billing_date, payment_status, customer_id, order_id)
VALUES (8, 'MONTHLY', 'N', NULL, 60.0, DATE '2026-11-14', 'PENDING', 6, 8);
INSERT INTO Billing (billing_id, billing_type, prepaid, card_last4, amount, billing_date, payment_status, customer_id, order_id)
VALUES (9, 'MONTHLY', 'N', NULL, 8.0, DATE '2026-11-18', 'PENDING', 1, 9);
INSERT INTO Billing (billing_id, billing_type, prepaid, card_last4, amount, billing_date, payment_status, customer_id, order_id)
VALUES (10, 'MONTHLY', 'N', NULL, 18.0, DATE '2026-11-14', 'PENDING', 6, 10);
INSERT INTO Billing (billing_id, billing_type, prepaid, card_last4, amount, billing_date, payment_status, customer_id, order_id)
VALUES (11, 'MONTHLY', 'N', NULL, 30.0, DATE '2026-10-27', 'PAID', 1, 11);

-- 8. RETURNS
INSERT INTO Return_Orders (return_id, return_date, reason, refund_amount, return_status, order_id)
VALUES (1, DATE '2026-11-13', 'Wrong size', 0, 'REQUESTED', 5);
INSERT INTO Return_Orders (return_id, return_date, reason, refund_amount, return_status, order_id)
VALUES (2, DATE '2026-11-12', 'Item not as described', 8.0, 'REFUNDED', 7);

-- 9. SPECIAL SHIPMENTS
INSERT INTO Special_Shipments (special_id, hazardous, hazmat_class, international, destination_country, customs_declaration_no, declared_value, package_id)
VALUES (1, 'Y', 'Class 9 - Lithium', 'N', NULL, NULL, NULL, 2);
INSERT INTO Special_Shipments (special_id, hazardous, hazmat_class, international, destination_country, customs_declaration_no, declared_value, package_id)
VALUES (2, 'Y', 'Class 6.2 Biohazard', 'N', NULL, NULL, NULL, 4);
INSERT INTO Special_Shipments (special_id, hazardous, hazmat_class, international, destination_country, customs_declaration_no, declared_value, package_id)
VALUES (3, 'N', NULL, 'Y', 'Netherlands', 'CD-2026-009817', 450.0, 6);

-- 10. TRACKING (one row per movement; warehouse_id only for scans inside a warehouse)
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (1, 11, 'PICKED_UP', TIMESTAMP '2026-10-27 09:00:00', 'Storrs, CT', 'Hartford Hub', NULL, 1, 1);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (2, 11, 'ARRIVED', TIMESTAMP '2026-10-27 13:00:00', 'Hartford Hub', 'New York Hub', 1, 1, 1);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (3, 11, 'DEPARTED', TIMESTAMP '2026-10-28 07:00:00', 'Hartford Hub', 'New York Hub', 1, 1, 1);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (4, 11, 'ARRIVED', TIMESTAMP '2026-10-28 15:00:00', 'New York Hub', 'Newark, NJ', 3, 1, 3);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (5, 11, 'DELIVERED', TIMESTAMP '2026-10-30 09:00:00', 'Newark, NJ', NULL, NULL, 3, 3);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (6, 6, 'PICKED_UP', TIMESTAMP '2026-11-08 09:00:00', 'Newark, NJ', 'New York Hub', NULL, 3, 3);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (7, 6, 'ARRIVED', TIMESTAMP '2026-11-08 15:00:00', 'New York Hub', 'Amsterdam, NL', 3, 3, 3);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (8, 6, 'DEPARTED', TIMESTAMP '2026-11-09 06:00:00', 'New York Hub', 'Amsterdam, NL', 3, 2, 3);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (9, 7, 'PICKED_UP', TIMESTAMP '2026-11-09 10:00:00', 'Hartford, CT', 'Hartford Hub', NULL, 1, 1);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (10, 7, 'ARRIVED', TIMESTAMP '2026-11-09 14:00:00', 'Hartford Hub', 'Hartford, CT', 1, 1, 4);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (11, 5, 'PICKED_UP', TIMESTAMP '2026-11-10 09:00:00', 'Newark, NJ', 'New York Hub', NULL, 3, 3);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (12, 5, 'ARRIVED', TIMESTAMP '2026-11-10 14:00:00', 'New York Hub', 'Hartford, CT', 3, 3, 3);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (13, 5, 'DEPARTED', TIMESTAMP '2026-11-11 07:00:00', 'New York Hub', 'Hartford, CT', 3, 3, 3);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (14, 7, 'OUT_FOR_DELIVERY', TIMESTAMP '2026-11-11 09:00:00', 'Hartford, CT', NULL, NULL, 1, 4);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (15, 7, 'DELIVERED', TIMESTAMP '2026-11-11 11:15:00', 'Hartford, CT', NULL, NULL, 1, 4);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (16, 5, 'DELIVERED', TIMESTAMP '2026-11-12 10:30:00', 'Hartford, CT', NULL, NULL, 3, 1);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (17, 6, 'DELIVERED', TIMESTAMP '2026-11-13 09:00:00', 'Amsterdam, NL', NULL, NULL, 2, 3);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (18, 8, 'PICKED_UP', TIMESTAMP '2026-11-14 09:00:00', 'Storrs, CT', 'Hartford Hub', NULL, 1, 1);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (19, 10, 'PICKED_UP', TIMESTAMP '2026-11-14 10:00:00', 'Providence, RI', 'Boston Hub', NULL, 3, 2);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (20, 8, 'ARRIVED', TIMESTAMP '2026-11-14 13:00:00', 'Hartford Hub', 'Boston Hub', 1, 1, 1);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (21, 3, 'PICKED_UP', TIMESTAMP '2026-11-15 09:00:00', 'Storrs, CT', 'Hartford Hub', NULL, 1, 1);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (22, 10, 'ARRIVED', TIMESTAMP '2026-11-15 09:00:00', 'Boston Hub', 'Cambridge, MA', 2, 3, 2);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (23, 3, 'ARRIVED', TIMESTAMP '2026-11-15 13:00:00', 'Hartford Hub', 'Boston Hub', 1, 1, 1);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (24, 3, 'DEPARTED', TIMESTAMP '2026-11-16 07:00:00', 'Hartford Hub', 'Boston Hub', 1, 4, 4);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (25, 1, 'PICKED_UP', TIMESTAMP '2026-11-16 08:00:00', 'Storrs, CT', 'Hartford Hub', NULL, 1, 1);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (26, 1, 'ARRIVED', TIMESTAMP '2026-11-16 12:00:00', 'Hartford Hub', 'Boston Hub', 1, 1, 1);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (27, 3, 'ARRIVED', TIMESTAMP '2026-11-16 20:00:00', 'Boston Hub', 'Cambridge, MA', 2, 4, 2);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (28, 1, 'DEPARTED', TIMESTAMP '2026-11-17 07:00:00', 'Hartford Hub', 'Boston Hub', 1, 1, 1);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (29, 4, 'PICKED_UP', TIMESTAMP '2026-11-17 08:00:00', 'Providence, RI', 'Boston Hub', NULL, 3, 2);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (30, 2, 'PICKED_UP', TIMESTAMP '2026-11-17 09:00:00', 'Hartford, CT', 'Hartford Hub', NULL, 1, 1);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (31, 2, 'ARRIVED', TIMESTAMP '2026-11-17 10:00:00', 'Hartford Hub', 'Albany, NY', 1, 1, 1);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (32, 4, 'ARRIVED', TIMESTAMP '2026-11-17 11:00:00', 'Boston Hub', 'Boston, MA', 2, 3, 2);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (33, 1, 'ARRIVED', TIMESTAMP '2026-11-17 15:00:00', 'Boston Hub', 'Boston, MA', 2, 1, 2);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (34, 8, 'DEPARTED', TIMESTAMP '2026-11-18 06:00:00', 'Hartford Hub', 'Boston Hub', 1, 4, 4);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (35, 1, 'DEPARTED', TIMESTAMP '2026-11-18 07:30:00', 'Boston Hub', 'Boston, MA', 2, 3, 2);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (36, 1, 'OUT_FOR_DELIVERY', TIMESTAMP '2026-11-18 08:00:00', 'Boston, MA', NULL, NULL, 3, 2);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (37, 9, 'PICKED_UP', TIMESTAMP '2026-11-18 09:00:00', 'Storrs, CT', 'Hartford Hub', NULL, 1, 1);
INSERT INTO Tracking (tracking_id, package_id, event_type, event_time, current_location, next_location, warehouse_id, transport_id, employee_id)
VALUES (38, 9, 'ARRIVED', TIMESTAMP '2026-11-18 11:00:00', 'Hartford Hub', 'Boston Hub', 1, 1, 1);

COMMIT;