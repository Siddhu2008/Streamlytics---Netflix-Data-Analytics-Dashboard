
-- Top 10 Netflix genres

SELECT
    TRIM(genre) AS genre,
    COUNT(*) AS total_titles
FROM netflix_titles,
UNNEST(STRING_TO_ARRAY(listed_in, ',')) AS genre
WHERE listed_in IS NOT NULL
GROUP BY TRIM(genre)
ORDER BY total_titles DESC
LIMIT 10;
