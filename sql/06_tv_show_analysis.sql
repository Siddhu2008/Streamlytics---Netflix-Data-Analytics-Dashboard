
-- =========================================
-- STREAMLYTICS
-- TV SHOW SEASON ANALYSIS
-- =========================================

-- 1. Distribution of TV Shows by season count

SELECT
    CAST(
        REGEXP_REPLACE(duration, '[^0-9]', '', 'g')
        AS INTEGER
    ) AS season_count,
    COUNT(*) AS total_shows
FROM netflix_titles
WHERE type = 'TV Show'
  AND duration ~ '^[0-9]+ Seasons?$'
GROUP BY season_count
ORDER BY total_shows DESC;

-- 2. Most common season count

SELECT
    MODE() WITHIN GROUP (
        ORDER BY CAST(
            REGEXP_REPLACE(duration, '[^0-9]', '', 'g')
            AS INTEGER
        )
    ) AS most_common_seasons
FROM netflix_titles
WHERE type = 'TV Show'
  AND duration ~ '^[0-9]+ Seasons?$';
