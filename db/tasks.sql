-- 1
SELECT d.full_name, SUM(m.amount), COUNT(m.amount)
FROM donations AS m
JOIN donors AS d
ON m.donor_id = d.id
GROUP BY d.id, d.full_name;

-- 2
SELECT s.company_name, COUNT(*)
FROM purchases AS p
JOIN suppliers AS s
ON p.supplier_id = s.id
GROUP BY s.id, s.company_name
HAVING COUNT(*) = (
    SELECT COUNT(*) AS a
    FROM purchases
    GROUP BY supplier_id
    ORDER BY a DESC
    LIMIT 1
);

-- 3
WITH i AS (
    SELECT
        i.id,
        i.purchase_id,
        i.quantity,
        i.unit_price,
        CASE
            WHEN i.drone_id IS NOT NULL THEN d.model_name
            WHEN i.machinery_id IS NOT NULL THEN m.name
            WHEN i.equipment_id IS NOT NULL THEN e.name
            ELSE '1'
        END AS item_name
    FROM purchase_items AS i
    LEFT JOIN drones AS d
    ON d.id = i.drone_id
    LEFT JOIN equipment AS e
    ON e.id = i.equipment_id
    LEFT JOIN machinery AS m
    ON m.id = i.machinery_id
)
SELECT s.company_name, p.purchase_date, p.status, i.quantity, i.item_name
FROM purchases AS p
JOIN i
ON i.purchase_id = p.id
JOIN suppliers AS s
ON p.supplier_id = s.id
WHERE p.purchase_date >= CURRENT_DATE - INTERVAL '3 months';

-- 4
SELECT unit_name, SUM(quantity) AS s
FROM shipment_items
JOIN army_units
ON army_units.id = shipment_items.unit_id
WHERE equipment_id IS NOT NULL
GROUP BY army_units.id, army_units.unit_name
HAVING SUM(quantity) = (
    SELECT SUM(quantity) AS sq
    FROM shipment_items
    WHERE equipment_id IS NOT NULL
    GROUP BY unit_id
    ORDER BY sq DESC
    LIMIT 1
);

-- 5
SELECT DISTINCT d.model_name
FROM shipments AS s
JOIN shipment_items AS si
ON s.id = si.shipment_id
JOIN drones AS d
ON d.id = si.drone_id
WHERE s.shipment_date >= CURRENT_DATE - INTERVAL '1 year';

-- 6
SELECT *
FROM donations
WHERE id IN (SELECT donation_id FROM donation_purchases);

-- 7

with si as (
    select case 
        when i.drone_id is not null then i.drone_id *10 +1
        when i.machinery_id is not null then i.machinery_id *10 +2
        when i.equipment_id is not null then i.equipment_id *10 +3
        else '1' end as item_name,
        unit_id
    from shipment_items as i
),

pi as (
    select case 
        when i.drone_id is not null then i.drone_id *10 +1
        when i.machinery_id is not null then i.machinery_id *10 +2
        when i.equipment_id is not null then i.equipment_id *10 +3
        else '1' end as item_name,
        purchase_id
    from purchase_items as i
)


SELECT
    au.unit_name,
    count(distinct(s.company_name))
FROM army_units au
JOIN si ON si.unit_id = au.id
JOIN  pi ON pi.item_name = si.item_name
JOIN purchases p ON pi.purchase_id = p.id
JOIN suppliers s ON p.supplier_id = s.id
group by au.unit_name
having count(distinct(s.company_name)) >1;
-- 8
SELECT AVG(amount)
FROM donations;

-- 9
SELECT *, (
    SELECT SUM(amount)
    FROM donations
    WHERE is_regular IS TRUE
) AS total_sum
FROM donations
WHERE is_regular IS TRUE;

-- 10
SELECT shipment_id, COUNT(equipment_id) AS count_eq, COUNT(machinery_id) AS count_ma
FROM shipment_items
GROUP BY shipment_id
HAVING COUNT(equipment_id) > 0 AND COUNT(machinery_id) > 0;

-- 11
SELECT *
FROM reports
WHERE report_date >= CURRENT_DATE - INTERVAL '1 year';

-- 12
SELECT unit_name, SUM(quantity) AS s
FROM shipment_items
JOIN army_units
ON army_units.id = shipment_items.unit_id
WHERE drone_id IS NOT NULL
GROUP BY army_units.id, army_units.unit_name
HAVING SUM(quantity) = (
    SELECT SUM(quantity) AS sq
    FROM shipment_items
    WHERE drone_id IS NOT NULL
    GROUP BY unit_id
    ORDER BY sq DESC
    LIMIT 1
);

-- 13
SELECT *
FROM suppliers
WHERE id IN (
    SELECT supplier_id
    FROM purchases
    GROUP BY supplier_id
    HAVING COUNT(*) > 1
);

-- 14
SELECT full_name, SUM(amount) AS sq
FROM donations
JOIN donors
ON donors.id = donations.donor_id
GROUP BY donors.id, donors.full_name
HAVING SUM(amount) = (
    SELECT SUM(amount) AS sq
    FROM donations
    GROUP BY donor_id
    ORDER BY sq DESC
    LIMIT 1
);

-- 15
SELECT m.machinery_type, SUM(pi.quantity) AS total_units
FROM purchase_items AS pi
JOIN machinery AS m
ON pi.machinery_id = m.id
GROUP BY m.machinery_type;
