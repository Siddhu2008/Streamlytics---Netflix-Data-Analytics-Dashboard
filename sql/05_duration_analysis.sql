
-- Movie duration analysis

SELECT
    ROUND(AVG(
        CAST(REGEXP_REPLACE(duration, '[^0-9]', '', 'g')
        AS INTEGER)
    ), 2) AS average_duration,

    PERCENTILE_CONT(0.5) WITHIN GROUP (
        ORDER BY CAST(REGEXP_REPLACE(duration, '[^0-9]', '', 'g')
        AS INTEGER)
    ) AS median_duration,

    MAX(CAST(REGEXP_REPLACE(duration, '[^0-9]', '', 'g')
    AS INTEGER)) AS maximum_duration,

    MIN(CAST(REGEXP_REPLACE(duration, '[^0-9]', '', 'g')
    AS INTEGER)) AS minimum_duration

FROM netflix_titles
WHERE type = 'Movie'
  AND duration ~ '^[0-9]+ min$';
