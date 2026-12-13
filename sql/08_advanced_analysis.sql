-- STREAMLYTICS
-- Analysis 8: Advanced SQL Analysis

-- 1. Classify movies by duration using CASE WHEN

SELECT
    title,
    duration,
    CASE
        WHEN CAST(
            REGEXP_REPLACE(duration, '[^0-9]', '', 'g')
            AS INTEGER
        ) < 90 THEN 'Short Movie'

        WHEN CAST(
            REGEXP_REPLACE(duration, '[^0-9]', '', 'g')
            AS INTEGER
        ) BETWEEN 90 AND 120 THEN 'Medium Movie'

        ELSE 'Long Movie'
    END AS duration_category

FROM netflix_titles
WHERE type = 'Movie'
  AND duration ~ '^[0-9]+ min$'
LIMIT 20;

-- 2. Count movies in each duration category

SELECT
    CASE
        WHEN CAST(
            REGEXP_REPLACE(duration, '[^0-9]', '', 'g')
            AS INTEGER
        ) < 90 THEN 'Short Movie'

        WHEN CAST(
            REGEXP_REPLACE(duration, '[^0-9]', '', 'g')
            AS INTEGER
        ) BETWEEN 90 AND 120 THEN 'Medium Movie'

        ELSE 'Long Movie'
    END AS duration_category,

    COUNT(*) AS total_movies

FROM netflix_titles

WHERE type = 'Movie'
  AND duration ~ '^[0-9]+ min$'

GROUP BY duration_category

ORDER BY total_movies DESC;

-- 3. Find the top 10 release years using a CTE

WITH yearly_content AS (
    SELECT
        release_year,
        COUNT(*) AS total_titles
    FROM netflix_titles
    GROUP BY release_year
)

SELECT
    release_year,
    total_titles
FROM yearly_content
ORDER BY total_titles DESC
LIMIT 10;

-- 4. Rank release years using RANK()

WITH yearly_content AS (
    SELECT
        release_year,
        COUNT(*) AS total_titles
    FROM netflix_titles
    GROUP BY release_year
)

SELECT
    release_year,
    total_titles,
    RANK() OVER (
        ORDER BY total_titles DESC
    ) AS year_rank
FROM yearly_content
ORDER BY year_rank
LIMIT 10;

-- 5. Compare three window ranking functions

WITH yearly_content AS (
    SELECT
        release_year,
        COUNT(*) AS total_titles
    FROM netflix_titles
    GROUP BY release_year
)

SELECT
    release_year,
    total_titles,

    RANK() OVER (
        ORDER BY total_titles DESC
    ) AS rank_position,

    DENSE_RANK() OVER (
        ORDER BY total_titles DESC
    ) AS dense_rank_position,

    ROW_NUMBER() OVER (
        ORDER BY total_titles DESC, release_year DESC
    ) AS row_number_position

FROM yearly_content
ORDER BY total_titles DESC
LIMIT 15;

-- 6. Rank release years separately for Movies and TV Shows

WITH yearly_content AS (
    SELECT
        type,
        release_year,
        COUNT(*) AS total_titles
    FROM netflix_titles
    GROUP BY type, release_year
)

SELECT
    type,
    release_year,
    total_titles,

    RANK() OVER (
        PARTITION BY type
        ORDER BY total_titles DESC
    ) AS category_rank

FROM yearly_content

ORDER BY type, category_rank
LIMIT 20;

-- 7. Find top 10 release years separately for Movies and TV Shows

WITH yearly_content AS (
    SELECT
        type,
        release_year,
        COUNT(*) AS total_titles
    FROM netflix_titles
    GROUP BY type, release_year
),

ranked_content AS (
    SELECT
        type,
        release_year,
        total_titles,

        RANK() OVER (
            PARTITION BY type
            ORDER BY total_titles DESC
        ) AS category_rank

    FROM yearly_content
)

SELECT *
FROM ranked_content
WHERE category_rank <= 10
ORDER BY type, category_rank;

-- 8. Find the top 5 countries using a subquery

SELECT
    country,
    total_titles
FROM (
    SELECT
        TRIM(country_name) AS country,
        COUNT(*) AS total_titles

    FROM netflix_titles,
    UNNEST(STRING_TO_ARRAY(country, ',')) AS country_name

    WHERE country IS NOT NULL
      AND country <> 'Unknown'

    GROUP BY TRIM(country_name)
) AS country_analysis

ORDER BY total_titles DESC
LIMIT 5;

-- 9. Country-wise analysis by content type

SELECT
    type,
    TRIM(country_name) AS country,
    COUNT(*) AS total_titles

FROM netflix_titles,
UNNEST(STRING_TO_ARRAY(country, ',')) AS country_name

WHERE country IS NOT NULL
  AND country <> 'Unknown'

GROUP BY type, TRIM(country_name)

ORDER BY type, total_titles DESC;

-- 9. Top 5 countries by Movies and TV Shows

WITH country_analysis AS (
    SELECT
        type,
        TRIM(country_name) AS country,
        COUNT(*) AS total_titles

    FROM netflix_titles,
    UNNEST(STRING_TO_ARRAY(country, ',')) AS country_name

    WHERE country IS NOT NULL
      AND country <> 'Unknown'

    GROUP BY type, TRIM(country_name)
),

ranked_countries AS (
    SELECT
        type,
        country,
        total_titles,

        ROW_NUMBER() OVER (
            PARTITION BY type
            ORDER BY total_titles DESC, country ASC
        ) AS country_rank

    FROM country_analysis
)

SELECT
    type,
    country,
    total_titles,
    country_rank

FROM ranked_countries

WHERE country_rank <= 5

ORDER BY type, country_rank;