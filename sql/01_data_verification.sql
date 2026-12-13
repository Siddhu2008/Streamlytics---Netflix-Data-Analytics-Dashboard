
-- =========================================
-- STREAMLYTICS
-- Netflix Dataset: Data Verification
-- =========================================

-- 1. Total number of records
SELECT COUNT(*) AS total_records
FROM netflix_titles;

-- 2. Check duplicate show IDs
SELECT
    show_id,
    COUNT(*) AS occurrences
FROM netflix_titles
GROUP BY show_id
HAVING COUNT(*) > 1;

-- 3. Check content types
SELECT
    type,
    COUNT(*) AS total_titles
FROM netflix_titles
GROUP BY type
ORDER BY total_titles DESC;

-- 4. Check missing or unknown values
SELECT
    COUNT(*) FILTER (
        WHERE director = 'Unknown'
    ) AS unknown_directors,
    COUNT(*) FILTER (
        WHERE country = 'Unknown'
    ) AS unknown_countries,
    COUNT(*) FILTER (
        WHERE rating = 'Unknown'
    ) AS unknown_ratings
FROM netflix_titles;
