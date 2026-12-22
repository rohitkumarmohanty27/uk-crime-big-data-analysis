# UK crime trend analysis with PySpark

An analysis of **65 million street-level police records** (December 2010 to May 2021) with Apache Spark, covering violent-crime trends, a SARIMA forecast and weapons-possession rates by area.

![Recorded violent crime against a forecast trained to February 2020](images/lockdown_forecast.png)

## Results

| Question | Finding |
|---|---|
| Is recorded violent crime rising? | Yes. Monthly records rose from about 58K in December 2010 to 172K in May 2021, levelling off from 2018. |
| Did the first lockdown break the trend? | Yes. April 2020 had **127.9K** offences against a forecast of **164.3K** (95% interval 154.1K to 174.5K), which is 22% lower. |
| Is weapons possession higher in Liverpool? | Yes, but it is not the highest. **7.65 per 1,000 residents** against 4.76 elsewhere (+61%), ranking 32nd of 348 local authorities. |
| Do weapons and drug offences move together? | No clear link. Correlation is **-0.05** (May 2013 to May 2021). |

Weapons rates are cumulative over May 2013 to May 2021, using 2011 Census populations.

![Monthly violent crime](images/violent_crime_trend.png)

## Method

1. Load the 2.3 GB compressed file in PySpark with an explicit schema.
2. Combine `Violent crime` with `Violence and sexual offences`, its name from May 2013.
3. Aggregate by month and area, and join to census population by LSOA.
4. Decompose the monthly series and fit SARIMA (1,1,1)(1,1,1,12).
5. Refit on data up to February 2020 to test the forecast out of sample.

## Corrections to the original notebook

The notebook is the original exploratory run. `scripts/recheck.py` corrects three things:

- **Correlation.** The notebook prints -0.47, because months before the weapons category existed were filled with zero.
- **Liverpool rate.** The notebook's average (7.76 vs 4.66) drops 12 Liverpool areas with no incidents. Including them gives 7.45 vs 4.67. The table above uses pooled totals.
- **Labels.** The notebook says "firearms", but the police category is `Possession of weapons`, which includes knives.

## Limitations

- Recorded crime reflects police recording practice as well as actual crime.
- Population data covers England and Wales only.
- Resident population understates exposure where many people travel through. Uttlesford (Stansted Airport) and Crawley (Gatwick Airport) rank near the top.

## Run it

```bash
pip install -r requirements.txt
python scripts/recheck.py        # uses the small aggregates in data/
```

For the full notebook, install Java, then put `all_crimes21_hdr.txt.gz`, `LSOA_pop_v2.csv` and `posttrans.csv` in `notebooks/data/`. These are not included because of their size. Street-level crime data is available from [data.police.uk](https://data.police.uk/data/).

## Data

Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Source: data.police.uk; population from the 2011 Census (ONS).
