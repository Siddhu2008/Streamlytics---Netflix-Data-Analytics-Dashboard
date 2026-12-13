
-- =========================================
-- STREAMLYTICS
-- CONTENT RATING ANALYSIS
-- =========================================

-- 1. Most common content ratings

SELECT
    rating,
    COUNT(*) AS total_titles
FROM netflix_titles
WHERE rating IS NOT NULL
  AND rating <> 'Unknown'
GROUP BY rating
ORDER BY total_titles DESC;

-- 2. Content ratings by type

SELECT
    type,
    rating,
    COUNT(*) AS total_titles
FROM netflix_titles
WHERE rating IS NOT NULL
  AND rating <> 'Unknown'
GROUP BY type, rating
ORDER BY type, total_titles DESC;

-- 3. Top 5 ratings overall

SELECT
    rating,
    COUNT(*) AS total_titles
FROM netflix_titles
WHERE rating IS NOT NULL
  AND rating <> 'Unknown'
GROUP BY rating
ORDER BY total_titles DESC
LIMIT 5;

-- 4. Check for invalid duration-like ratings
SELECT *
FROM netflix_titles
WHERE rating ~ '^[0-9]+ min$';