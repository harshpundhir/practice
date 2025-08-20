/*
Questions:
FILM: TITLE, DESCRIPTION, RATINGS, LENGTH, RELEASE_YEAR
- How would you select unique titles from table film and arrange them in descending order/ascending order?
- How will you extend the order to 1st order by length and then by title? 
- SELECT title FROM film WHERE release_year > 2006 AND release_year < 2008; - How will you write this without ><?
- Image is pattern in LIKE "%ima%" or "%ma__%"
- Will the same hold if LIKE is ILIKE?

*/

-- aggregations (COUNT, AVG, MIN, MAX, SUM)
SELECT COUNT(*) FROM film;
SELECT COUNT("release_year") FROM film;
SELECT COUNT(DISTINCT "release_year") FROM film;
SELECT ROUND(MIN("release_year"),2) AS "minimu", MAX("release_year") FROM film;

-- basic query SELECT <col1>, ... from <table> 
SELECT * FROM actor LIMIT 10;
SELECT first_name, last_name FROM actor LIMIT 5;
SELECT "first_name", "last_name" FROM actor LIMIT 5;

/* conventions:
- SQL keywords are in uppercase
- table names, column names, and aliases are in lowercase in double quotes
- string literals are in single quotes (vars)
*/


-- Conditionals on data =, != (<>), <, >, <=, >=
SELECT * FROM actor WHERE first_name='BOB';
SELECT * FROM actor WHERE first_name!='BOB' LIMIT 5;


-- Logical operators AND, OR, NOT

SELECT * FROM actor WHERE not last_name='CHASE' LIMIT 5;
SELECT * FROM actor WHERE first_name='ED' AND last_name='CHASE';
SELECT * FROM actor WHERE first_name='ED' OR last_name='CHASE';

-- NULLS
SELECT "title","description" FROM film WHERE original_language_id IS NULL LIMIT 5;

-- Matching ; string like % (match any character) and _ (match single character)
SELECT title, "description" from film WHERE "title" LIKE '%image%';
-- anything before or after IMAGE - %love% (case sensitive) for case insensitive use ILIKE
SELECT "title", "description" from film WHERE "title" LIKE 'IMAG_%';
-- one response goes away cause image was at the end (IMAG_% - IMAG foloowed by one character then anything)

/*SQL RANGES - BETWEEN __ AND ___ (equivalent >= AND <=*/
SELECT "title", "description" FROM film WHERE release_year BETWEEN 2006 AND 2007 LIMIT 10;

-- order by ASC (default) DESC - arrange the results in ascending or descending order
SELECT DISTINCT "title" from film ORDER BY "length" DESC LIMIT 5;
SELECT "title" from film ORDER BY "length" ASC, "title" DESC LIMIT 5;
