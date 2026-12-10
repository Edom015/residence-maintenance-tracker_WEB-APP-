CREATE TABLE residences (
    residence_id  SERIAL PRIMARY KEY,
    name          VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE rooms (
    room_id       SERIAL PRIMARY KEY,
    residence_id  INT NOT NULL REFERENCES residences(residence_id),
    room_number   VARCHAR(10) NOT NULL,
    floor         VARCHAR(20),
    UNIQUE (residence_id, room_number)
);

CREATE TABLE items (
    item_id    SERIAL PRIMARY KEY,
    item_name  VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE users (
    user_id        SERIAL PRIMARY KEY,
    username       VARCHAR(50) NOT NULL UNIQUE,
    password_hash  VARCHAR(255) NOT NULL,
    full_name      VARCHAR(100) NOT NULL,
    role           VARCHAR(20) NOT NULL CHECK (role IN ('house_parent', 'maintenance')),
    residence_id   INT REFERENCES residences(residence_id)
);

CREATE TABLE issues (
    issue_id     SERIAL PRIMARY KEY,
    room_id      INT NOT NULL REFERENCES rooms(room_id),
    item_id      INT NOT NULL REFERENCES items(item_id),
    reported_by  INT NOT NULL REFERENCES users(user_id),
    description  TEXT NOT NULL,
    status       VARCHAR(20) NOT NULL DEFAULT 'sent'
                 CHECK (status IN ('sent', 'seen', 'scheduled', 'fixed')),
    created_at   TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at   TIMESTAMP NOT NULL DEFAULT NOW(),
    fixed_at     TIMESTAMP
);

CREATE TABLE messages (
    message_id  SERIAL PRIMARY KEY,
    issue_id    INT NOT NULL REFERENCES issues(issue_id),
    sender_id   INT NOT NULL REFERENCES users(user_id),
    body        TEXT NOT NULL,
    created_at  TIMESTAMP NOT NULL DEFAULT NOW()
);

INSERT INTO residences (name) VALUES
('Freedom Square 1'), ('Freedom Square 2'), ('Anglo Residence'),
('Heroes Residence'), ('Seriti Residence'), ('MG Residence 1'),
('MG Residence 2'), ('Sacco Residence'), ('Postgrad Residence'),
('De Beers Residence');

INSERT INTO rooms (residence_id, room_number, floor)
SELECT
    r.residence_id,
    'U' || CASE WHEN f.base = 0 THEN LPAD(n::text, 2, '0') ELSE (f.base + n)::text END,
    f.floor_name
FROM residences r
CROSS JOIN (VALUES
    (0,   'Ground floor', 6),
    (100, 'First floor',  7),
    (200, 'Second floor', 7),
    (300, 'Third floor',  7)
) AS f(base, floor_name, room_count)
CROSS JOIN LATERAL generate_series(1, f.room_count) AS n;

INSERT INTO items (item_name) VALUES
('Study lamp'), ('Table'), ('Bed'), ('Door'), ('Main light'),
('Towel rail'), ('Wardrobe'), ('Window'), ('Socket');