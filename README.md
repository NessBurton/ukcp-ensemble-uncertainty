# ukcp-ensemble-uncertainty

Mapping spatial uncertainty in projected UK precipitation using ensemble agreement, with Python and the CHESS-SCAPE 1km climate projections.

This is a Python re-implementation of a method I originally developed in R for the B4EST project FFMPs_Sweden.R

## Background
In the original B4EST analysis, predictions of tree performance (height) in Sweden using climate data from five different GCMs were reclassified against a threshold and mapped to show how many models agreed. This repository aims to apply the same idea to precipitation across the ensemble members and emissions scenarios in CHESS-SCAPE, using Python instead of R.

Once I'm familiar with the data, I need to decide on what I'm interested in understanding about the uncertainty of precipitation projections. Options:
- Set a threshold e.g. areas which exceed x mm rainfall
- Percentage change from baseline e.g. areas which agree on exceeding a 1980-1999 baseline by x %
- Sign agreement e.g. areas where all four members agree on an increase (or decrease)
- Seasonal version e.g. winter vs. summer of any of these

## Data
CHESS-SCAPE: Future projections of meteorological variables at 1 km resolution for the United Kingdom 1980-2080 derived from UK Climate Projections 2018
- Four ensemble members for each of four RCPs (2.6, 4.5, 6.0, 8.5), with and without bias correction
- Daily, monthly, seasonal and annual means, plus 20-year monthly climatologies
- 1 km, British National Grid, netCDF, 360-day calendar
- Precipitation variable: pr (kg m-2 s-1; multiply by 86400 for mm/day)
- Open Government Licence v3

Citation:
Met Office Hadley Centre (2018): UKCP18 Regional Projections on a 12km grid over the UK for 1980-2080. Centre for Environmental Data Analysis, date of citation. https://catalogue.ceda.ac.uk/uuid/589211abeb844070a95d061c8cc7f604

Data are not stored in this repository.

## Roadmap
- [x] Develop, test and finalise a download script
- [ ] Inspect one file & build understanding of data structure etc.
- [ ] Build an array
- [ ] Reproduce a simple agreement map for a single RCP
- [ ] Extend to all RCPs - consider comparing between seasons and/or bias-corrected vs. uncorrected data
- [ ] Possibly calculate zonal summaries by region e.g. counties/catchments

## Acknowledgements
I developed the original R method within the [B4EST project](https://b4est.eu/) (Adaptive Breeding for Better Forests). CHESS-SCAPE data produced by UKCEH and distributed by CEDA.

## Licence
Code: MIT. Data: Open Government License v3.

## Author
Vanessa Burton