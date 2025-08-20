-- Relations : One to One, One to Many, Many to Many

-- Subqueries
SELECT first_name,last_name FROM actor WHERE actor_id IN (
    SELECT actor_id FROM film_actor WHERE film_id IN (
    SELECT film_id FROM film WHERE title = 'ACADEMY DINOSAUR'
    )
);

-- FOr one to many = can be used, for many to many IN can be used

-- JOINs
SELECT * FROM actor 
JOIN film_actor ON actor.actor_id = film_actor.actor_id