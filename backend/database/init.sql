-- init.sql
-- Run this to create the database schema (use the Makefile)

-- Drop tables if they exist (for reset)
DROP TABLE IF EXISTS Relationship;
DROP TABLE IF EXISTS Person;

-- Create the Person table
CREATE TABLE IF NOT EXISTS Person (
    id SERIAL PRIMARY KEY,
    first_name TEXT NOT NULL,
    middle_name TEXT,
    last_name TEXT NOT NULL,
    maiden_name TEXT,
    birthday DATE,
    sex TEXT,
    birth_location TEXT,
    death_date DATE,
    death_location TEXT,
    country_of_origin TEXT,
    education_degree TEXT,
    misc_info TEXT
);

-- Create the Relationship table
CREATE TABLE IF NOT EXISTS Relationship (
    person1_id INT NOT NULL,
    person2_id INT NOT NULL,
    relation TEXT NOT NULL,
    PRIMARY KEY (person1_id, person2_id),
    FOREIGN KEY (person1_id) REFERENCES Person(id) ON DELETE CASCADE,
    FOREIGN KEY (person2_id) REFERENCES Person(id) ON DELETE CASCADE
);
