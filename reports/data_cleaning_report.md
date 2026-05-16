# PharmaIQ Data Cleaning Report

## Overview

This report summarizes the data cleaning and validation process performed on the PharmaIQ datasets.

## Cleaning Steps Applied

- Removed duplicate rows
- Trimmed extra spaces from text values
- Converted numeric columns to valid numeric types
- Converted date columns to valid date format
- Removed invalid product prices
- Removed invalid stock and reorder values
- Removed invalid sales quantities
- Validated discount values between 0 and 1
- Cleaned external FDA shortage text fields

## Dataset Summary

### categories

- Raw rows: 12
- Cleaned rows: 12
- Rows removed: 0
- Duplicate rows in raw data: 0
- Missing values in raw data: 0
- Missing values after cleaning: 0

### suppliers

- Raw rows: 20
- Cleaned rows: 20
- Rows removed: 0
- Duplicate rows in raw data: 0
- Missing values in raw data: 0
- Missing values after cleaning: 0

### products

- Raw rows: 2000
- Cleaned rows: 2000
- Rows removed: 0
- Duplicate rows in raw data: 0
- Missing values in raw data: 0
- Missing values after cleaning: 0

### sales

- Raw rows: 50000
- Cleaned rows: 50000
- Rows removed: 0
- Duplicate rows in raw data: 0
- Missing values in raw data: 0
- Missing values after cleaning: 0

### fda_drug_shortages

- Raw rows: 1680
- Cleaned rows: 1679
- Rows removed: 1
- Duplicate rows in raw data: 1
- Missing values in raw data: 8480
- Missing values after cleaning: 8476

