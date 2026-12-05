-- NourishOS Snowflake schema bootstrap
-- Run with a role permitted to create objects in the selected database.

CREATE DATABASE IF NOT EXISTS NOURISHOS;
USE DATABASE NOURISHOS;

CREATE SCHEMA IF NOT EXISTS RAW COMMENT = 'Immutable public source extracts';
CREATE SCHEMA IF NOT EXISTS STAGED COMMENT = 'Typed, cleaned and deduplicated source data';
CREATE SCHEMA IF NOT EXISTS FEATURES COMMENT = 'Geography feature marts and derived scores';
CREATE SCHEMA IF NOT EXISTS APP COMMENT = 'Application-optimized read views';
CREATE SCHEMA IF NOT EXISTS META COMMENT = 'Source registry, audit and methodology metadata';
