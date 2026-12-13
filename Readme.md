# Netflix Catalog Exploratory Data Analysis Report

## Report scope

This report consolidates the data-understanding, data-cleaning, and five analyses in the Streamlytics exploratory analysis into one reference document.

- **Source data:** `data/raw/netflix_titles.csv`
- **Cleaned data:** `data/processed/netflix_cleaned.csv`
- **Analysis source:** `notebooks/03_exploratory_analysis.ipynb`
- **Final dataset:** 8,807 titles and 12 columns
- **Content types:** Movie and TV Show
- **Analysis period represented by release year:** 1925–2021

## Executive summary

The catalog is strongly movie-oriented: 6,131 titles (69.62%) are movies and 2,676 titles (30.38%) are TV shows. The United States is the largest production-country association, while International Movies and Dramas are the leading genre associations. The catalog peaks by original release year in 2018, when 1,147 titles were released. The typical movie is about 98–100 minutes long, and 67% of TV shows have a one-season record.

## Data-cleaning methodology

The cleaned dataset was created from the 8,807-row raw Netflix catalog with the following steps:

1. **Loaded and profiled the source:** Verified the original shape as 8,807 rows by 12 columns and identified missing values.
2. **Replaced missing categorical metadata:** Missing values in `director`, `cast`, `country`, and `rating` were replaced with `"Unknown"`.
3. **Parsed dates:** `date_added` was stripped of surrounding whitespace and converted to a datetime type with invalid values coerced to missing.
4. **Cleaned text fields:** Leading and trailing whitespace was removed from object/text columns.
5. **Removed duplicates:** The dataset was checked before and after duplicate removal; no duplicate rows were found.
6. **Preserved unresolved fields:** `date_added` remained missing where source dates were unavailable, and `duration` was left unchanged until type-specific parsing during analysis.
7. **Saved the cleaned dataset:** The final cleaned file has 8,807 rows and 12 columns.

### Missing-value profile before cleaning

| Column | Missing count | Missing percentage |
|---|---:|---:|
| `director` | 2,634 | 29.91% |
| `cast` | 825 | 9.37% |
| `country` | 831 | 9.44% |
| `date_added` | 10 | 0.11% |
| `rating` | 4 | 0.05% |
| `duration` | 3 | 0.03% |
| Other columns | 0 | 0.00% |

No duplicates were present in the source or cleaned datasets.

## Analysis 1: Netflix content distribution

### Key numerical findings

| Content type | Number of titles | Share |
|---|---:|---:|
| Movie | 6,131 | 69.62% |
| TV Show | 2,676 | 30.38% |

### Business insight

Movies form nearly 70% of the catalog, giving the platform a strong film-led core. For acquisition and merchandising decisions, a film-heavy catalog should be balanced by ensuring a sufficient number of serialized titles, because TV shows can support repeat viewing and ongoing subscriber engagement.

### Conclusion

The catalog contains considerably more movies than TV shows.

![Netflix content distribution](screenshots/01_content_distribution.png)

## Analysis 2: Country-wise content distribution

### Key numerical findings

The country field was split on commas because many titles list multiple countries. `"Unknown"` values were excluded from the ranking, and each country association was counted separately.

| Country | Country-title associations |
|---|---:|
| United States | 3,690 |
| India | 1,046 |
| United Kingdom | 806 |
| Canada | 445 |
| France | 393 |
| Japan | 318 |
| Spain | 232 |
| South Korea | 231 |
| Germany | 226 |
| Mexico | 169 |

### Business insight

The United States is the dominant contributor, but India, the United Kingdom, Canada, France, Japan, South Korea, and several other countries also have substantial representation. This mix supports an international-content strategy and suggests that regional localization and local-language promotion can complement the U.S. catalog.

### Conclusion

The United States has the highest number of country-title associations, followed by India and the United Kingdom.

![Top 10 countries by Netflix content](screenshots/02_country_distribution.png)

## Analysis 3: Genre analysis

### Key numerical findings

The `listed_in` field was split on commas and each genre association was counted. A title can contribute to multiple genre totals.

| Genre | Genre-title associations |
|---|---:|
| International Movies | 2,752 |
| Dramas | 2,427 |
| Comedies | 1,674 |
| International TV Shows | 1,351 |
| Documentaries | 869 |
| Action & Adventure | 859 |
| TV Dramas | 763 |
| Independent Movies | 756 |
| Children & Family Movies | 641 |
| Romantic Movies | 616 |

### Business insight

International Movies is the leading genre association, followed by Dramas and Comedies. The strong international and drama representation can guide acquisition toward globally appealing drama content, cross-border catalogs, and localized genre collections.

### Conclusion

International Movies has the highest number of genre associations in the catalog.

![Top 10 Netflix genres](screenshots/03_genre_distribution.png)

## Analysis 4: Netflix content release trends

### Key numerical findings

- Earliest release year: 1925
- Latest release year: 2021
- Peak release year: 2018
- Titles released in 2018: 1,147
- 2017: 1,032 titles
- 2019: 1,030 titles
- 2020: 953 titles
- 2016: 902 titles
- 2021: 592 titles

### Business insight

Representation increases substantially across the recent period, with 2016–2020 showing the strongest cluster of titles. The concentration of newer and recent releases can support recommendation freshness, but the catalog also includes a long tail of older content that can support discovery collections and nostalgia-based campaigns.

### Conclusion

The catalog has broad historical coverage, but 2018 is the peak original-release year and the recent 2016–2020 period is strongly represented.

![Movies and TV shows by release year](screenshots/04_release_trends.png)

## Analysis 5: Movie duration and TV show season distribution

### Key numerical findings

**Movies**

| Measure | Value |
|---|---:|
| Average duration | 99.58 minutes |
| Median duration | 98 minutes |
| Maximum duration | 312 minutes |
| Minimum duration | 3 minutes |

**TV shows**

| Measure | Value |
|---|---:|
| Total TV shows | 2,676 |
| TV shows with one season | 1,793 |
| Share with one season | 67.00% |
| Average season count | 1.76 |
| Median season count | 1 |
| Maximum season count | 17 |

Duration and season counts were extracted from the first numeric value in the `duration` field. The analysis includes 6,131 movies and 2,676 TV shows.

### Business insight

The average and median movie durations are close, at approximately 99.6 and 98 minutes, indicating a consistent feature-length catalog. Most TV shows are short-lived catalog entries or limited series with only one season. This supports a mix of long-form movie recommendations and a high-volume but shallow TV series catalog; retention strategies may benefit from promoting successful multi-season franchises.

### Conclusion

Movies cluster around feature length, while most TV shows have only one season.

![Movie duration and TV show season distributions](screenshots/05_duration_and_seasons.png)

## Combined business recommendations

1. **Maintain a film-led core:** Continue investing in films, while preserving enough TV shows to support repeat viewing and retention.
2. **Prioritize international and drama acquisition:** International Movies and Dramas have the strongest genre representation.
3. **Strengthen regional merchandising:** The United States, India, and the United Kingdom are the largest country associations; develop market-specific collections around these and other top regions.
4. **Refresh catalog recommendations around recent releases:** 2016–2020 is highly represented, with 2018 as the peak release year.
5. **Develop series franchises:** Because 67% of TV shows have one season, multi-season successes should be promoted, extended, or used as anchors for franchise expansion.
6. **Tune viewing experiences by duration:** Position approximately 90–100-minute movies for quick viewing sessions and surface very short or very long films in appropriate collections.

## Scope and methodology notes

- Country and genre rankings count associations rather than unique titles, because a title may belong to multiple countries or genres.
- `"Unknown"` country values were excluded only from the country analysis.
- Movie duration values were interpreted as minutes; TV show duration values were interpreted as season counts.
- Release-year trends include every title in the cleaned dataset and compare original release year, not catalog-addition date.
