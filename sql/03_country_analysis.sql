
-- Country-wise distribution

SELECT
    TRIM(country_name) AS country,
    COUNT(*) AS total_titles
FROM netflix_titles,
UNNEST(STRING_TO_ARRAY(country, ',')) AS country_name
WHERE country IS NOT NULL
  AND country <> 'Unknown'
GROUP BY TRIM(country_name)
ORDER BY total_titles DESC
LIMIT 10;
