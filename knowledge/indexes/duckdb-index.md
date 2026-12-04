# Índice — *Spatial Data Management with DuckDB* (240 páginas)

Título completo: "Spatial Data Management with DuckDB: From SQL Basics to Advanced Geospatial Analytics" — Qiusheng Wu (2025).
Livro 100% focado em dados espaciais com DuckDB (não é um livro genérico de DuckDB). Numeração de página abaixo = página impressa do livro.

## Preface (p. 1)
- Introduction (p. 3)
- Who This Book Is For (p. 3)
- What This Book Covers (p. 5)
- Getting the Most Out of This Book (p. 6)
- Conventions Used in This Book (p. 7)
- Downloading the Code Examples (p. 7)
- Video Tutorials and Supplementary Resources (p. 8)
- Community and Feedback (p. 8)
- Acknowledgments (p. 9)
- About the Author (p. 9)
- Licensing and Copyright (p. 10)

## Parte I: DuckDB Foundations (p. 11)

### Capítulo 1. Getting Started with DuckDB (p. 13)
- 1.1 Introduction (p. 13)
- 1.2 Learning Objectives (p. 13)
- 1.3 What Makes DuckDB Different from Traditional Databases (p. 13)
- 1.4 When (and When Not) to Use DuckDB for Spatial Work (p. 15)
- 1.5 Installing DuckDB CLI and Running Your First Query (p. 16)
- 1.6 Installing the DuckDB Python Client (p. 18)
- 1.7 Installing Visual Studio Code (p. 21)
- 1.8 Using the DuckDB UI (p. 24)
- 1.9 Installing DBeaver SQL IDE (p. 25)
- 1.10 Key Takeaways (p. 29)
- 1.11 Exercises (p. 30)

### Capítulo 2. Essential SQL for Spatial Analysis (p. 33)
- 2.1 Introduction (p. 33)
- 2.2 Learning Objectives (p. 33)
- 2.3 Sample Datasets (p. 34)
- 2.4 Setting Up the Environment (p. 34)
- 2.5 Connecting To DuckDB (p. 35)
- 2.6 Install Extensions (p. 35)
- 2.7 Reading CSV Files from URLs (p. 36)
- 2.8 Creating Tables for Better Performance (p. 37)
- 2.9 The SQL SELECT Statement (p. 38)
- 2.10 Filtering Data with the WHERE Clause (p. 45)
- 2.11 Pattern Matching with LIKE (p. 47)
- 2.12 The IN Operator (p. 48)
- 2.13 The BETWEEN Operator (p. 49)
- 2.14 Combining Data with SQL Joins (p. 50)
- 2.15 Query Plans and Performance (p. 56)
- 2.16 Aggregating Data for Summary Statistics (p. 56)
- 2.17 Conditional Statements (p. 60)
- 2.18 Saving Results (p. 61)
- 2.19 Advanced SQL Features for Spatial Analysis (p. 62)
- 2.20 SQL Comments and Documentation (p. 66)
- 2.21 Key Takeaways (p. 67)
- 2.22 Exercises (p. 68)

### Capítulo 3. DuckDB Python Integration (p. 73)
- 3.1 Introduction (p. 73)
- 3.2 Learning Objectives (p. 73)
- 3.3 Sample Datasets (p. 74)
- 3.4 Installation and Setup (p. 75)
- 3.5 Installing and Loading Extensions (p. 76)
- 3.6 Reading Data from Multiple Sources (p. 77)
- 3.7 Seamless Integration with Pandas DataFrames (p. 80)
- 3.8 Polars Interoperability (p. 83)
- 3.9 Result Conversion and Output Formats (p. 83)
- 3.10 Writing Data To Disk (p. 86)
- 3.11 Persistent Storage and Database Files (p. 86)
- 3.12 Prepared Statements and Parameters (p. 89)
- 3.13 Key Takeaways (p. 89)
- 3.14 Exercises (p. 91)

## Parte II: Spatial Data Operations (p. 95)

### Capítulo 4. Loading Spatial Data Formats (p. 97) — [RELEVANTE]
- 4.1 Introduction (p. 97)
- 4.2 Learning Objectives (p. 98)
- 4.3 Sample Datasets (p. 98)
- 4.4 Installation and Setup (p. 99)
- 4.5 Installing and Loading Extensions (p. 100)
- 4.6 Downloading Sample Data (p. 101)
- 4.7 Loading CSV Files with Coordinates (p. 101)
- 4.8 Loading JSON Files (p. 104)
- 4.9 Querying Pandas DataFrames Directly (p. 106)
- 4.10 Loading Parquet Files for Performance (p. 108) — [RELEVANTE]
- 4.11 Loading GeoJSON Files with Spatial Geometries (p. 110) — [RELEVANTE]
- 4.12 Loading Shapefiles into Modern Workflows (p. 116) — [RELEVANTE]
- 4.13 Loading GeoParquet for Cloud-Native Spatial Analysis (p. 118) — [RELEVANTE — GeoParquet]
- 4.14 Data Loading Performance Strategies (p. 120) — [RELEVANTE — performance]
- 4.15 Troubleshooting Common Data Loading Issues (p. 121)
- 4.16 Key Takeaways (p. 121)
- 4.17 Exercises (p. 123)

### Capítulo 5. Exporting and Converting Spatial Data (p. 127) — [RELEVANTE]
- 5.1 Introduction (p. 127)
- 5.2 Learning Objectives (p. 128)
- 5.3 Sample Datasets (p. 129)
- 5.4 Installation and Setup (p. 129)
- 5.5 Installing and Loading Extensions (p. 130)
- 5.6 Loading Sample Data (p. 131)
- 5.7 Exporting to Pandas DataFrames (p. 133)
- 5.8 Exporting to CSV Files (p. 137)
- 5.9 Exporting to JSON Files (p. 141)
- 5.10 Exporting to Excel Files (p. 143)
- 5.11 Exporting to Parquet Files (p. 146) — [RELEVANTE]
- 5.12 Exporting to GeoJSON Format (p. 148) — [RELEVANTE]
- 5.13 Exporting to Shapefile Format (p. 152)
- 5.14 Exporting to GeoPackage Format (p. 153)
- 5.15 Key Takeaways (p. 155)
- 5.16 Exercises (p. 156)

### Capítulo 6. Geometry Operations and Functions (p. 161) — [RELEVANTE]
- 6.1 Introduction (p. 161)
- 6.2 Learning Objectives (p. 161)
- 6.3 Sample Datasets (p. 162)
- 6.4 Installation and Setup (p. 163)
- 6.5 Connecting to DuckDB and Loading Extensions (p. 164) — [RELEVANTE — extensão spatial]
- 6.6 Understanding Geometry Types (p. 166)
- 6.7 Working with Points (p. 168)
- 6.8 Working with Linestrings (p. 172)
- 6.9 Working with Polygons (p. 173)
- 6.10 Working with Collections (p. 175)
- 6.11 Visualizing NYC Spatial Data (p. 176)
- 6.12 Geometry Processing (p. 179)
- 6.13 Geometry Validity and Robustness (p. 182)
- 6.14 Key Takeaways (p. 184)
- 6.15 Exercises (p. 186)

### Capítulo 7. Spatial Queries and Relationships (p. 191) — [RELEVANTE]
- 7.1 Introduction (p. 191)
- 7.2 Learning Objectives (p. 192)
- 7.3 Sample Datasets (p. 192)
- 7.4 Installation and Setup (p. 193)
- 7.5 Connecting to DuckDB and Loading Extensions (p. 193)
- 7.6 Understanding Spatial Relationships (p. 194)
- 7.7 Testing Geometric Identity (p. 195)
- 7.8 Topological Relationships (p. 197)
- 7.9 Distance-Based Relationships (p. 205)
- 7.10 Filtering by Proximity Threshold (p. 207)
- 7.11 Nearest Neighbor Queries (p. 208)
- 7.12 Key Takeaways (p. 209)
- 7.13 Exercises (p. 210)

### Capítulo 8. Advanced Spatial Joins (p. 213) — [RELEVANTE — join espacial]
- 8.1 Introduction (p. 213)
- 8.2 Learning Objectives (p. 213)
- 8.3 Sample Datasets (p. 214)
- 8.4 Installation (p. 215)
- 8.5 Library Import and Configuration (p. 215)
- 8.6 Connecting to DuckDB (p. 215)
- 8.7 Intersection Joins (p. 216) — [RELEVANTE — ST_Intersects, point-in-polygon]
- 8.8 Distance Within Joins (p. 221) — [RELEVANTE — ST_DWithin]
- 8.9 Advanced Join (p. 225)
- 8.10 Coordinate System Transformations (p. 227) — [RELEVANTE — ST_Transform, EPSG/CRS]
- 8.11 Spatial Relationship Functions Reference (p. 229) — [RELEVANTE — tabela de predicados]
- 8.12 Key Takeaways (p. 230)
- 8.13 Exercises (p. 232)

### Capítulo 9. Interactive Data Visualization (p. 237)
- 9.1 Introduction (p. 237)
- 9.2 Learning Objectives (p. 237)
- 9.3 Sample Datasets (p. 238)
- 9.4 Installation and Setup (p. 238)
- 9.5 Downloading Sample Data (p. 239)
- 9.6 Connecting to DuckDB and Loading Extensions (p. 239)
- 9.7 Visualizing Point Data (p. 240)
- 9.8 Visualizing Line Data (p. 243)
- 9.9 Visualizing Polygon Data (p. 246)
- 9.10 Key Takeaways (p. 251)
- 9.11 Exercises (p. 253)

### Capítulo 10. Working with Vector Tiles and PMTiles (p. 257)
- 10.1 Introduction (p. 257)
- 10.2 Learning Objectives (p. 258)
- 10.3 Sample Datasets (p. 259)
- 10.4 Installation and Setup (p. 259)
- 10.5 Visualizing Vector Tiles Directly from Files (p. 260)
- 10.6 Converting Vector Data to PMTiles (p. 264)
- 10.7 Visualizing PMTiles (p. 266)
- 10.8 Key Takeaways (p. 275)
- 10.9 Exercises (p. 277)

## Parte III: Real-World Geospatial Analytics (p. 281)

### Capítulo 11. Analyzing US National Wetlands Inventory (p. 283) — [RELEVANTE — caso de uso: polígonos ambientais em escala nacional]
- 11.1 Introduction (p. 283)
- 11.2 Learning Objectives (p. 284)
- 11.3 Datasets Used in This Chapter (p. 284)
- 11.4 Understanding the Dataset Source (p. 287)
- 11.5 Accessing Wetland Data with DuckDB (p. 289)
- 11.6 Visualizing Wetland Distributions (p. 292)
- 11.7 National-Scale Wetland Analysis (p. 296)
- 11.8 Key Takeaways (p. 308)
- 11.9 Exercises (p. 310)

### Capítulo 12. Analyzing Global Building Footprints (p. 313) — [RELEVANTE — muito próximo de um caso de uso real: detecção de construção em escala global via Overture Maps]
- 12.1 Introduction (p. 313)
- 12.2 Learning Objectives (p. 314)
- 12.3 About the Dataset (p. 314)
- 12.4 Installation and Setup (p. 317)
- 12.5 Installing and Loading Extensions (p. 317)
- 12.6 Exploring Available Data (p. 318)
- 12.7 Regional Analysis with Bounding Box Filtering (p. 321)
- 12.8 Multi-Region Comparison (p. 330)
- 12.9 Data Source Filtering and Quality Assessment (p. 335)
- 12.10 Grid-Based Spatial Aggregation (p. 340)
- 12.11 Aggregating Building Data with H3 Hexagonal Grids (p. 345) — [RELEVANTE — agregação espacial em escala global]
- 12.12 Key Takeaways (p. 355)
- 12.13 Exercises (p. 357)

### Capítulo 13. Analyzing NYC Taxi Data (p. 361) — [RELEVANTE — caso de uso de performance/escala]
- 13.1 Introduction (p. 361)
- 13.2 Learning Objectives (p. 362)
- 13.3 About the Dataset (p. 362)
- 13.4 Installation (p. 364)
- 13.5 Library Import (p. 365)
- 13.6 Installing and Loading Extensions (p. 365)
- 13.7 Loading Taxi Data (p. 365)
- 13.8 Temporal Analysis (p. 369)
- 13.9 Loading Taxi Zone Lookup Data (p. 376)
- 13.10 Spatial Analysis (p. 379)
- 13.11 Trip Flow Analysis (p. 386)
- 13.12 Payment and Economic Analysis (p. 390)
- 13.13 Passenger Behavior Analysis (p. 394)
- 13.14 Multi-Month Analysis (p. 395)
- 13.15 Visualization (p. 398)
- 13.16 Performance Optimization Tips (p. 404) — [RELEVANTE — filter early, sampling]
- 13.17 Key Takeaways (p. 405)
- 13.18 Exercises (p. 407)

### Capítulo 14. Developing Interactive Dashboards with Voilà and Solara (p. 409)
- 14.1 Introduction (p. 409)
- 14.2 Learning Objectives (p. 410)
- 14.3 Installing Voilà and Solara (p. 411)
- 14.4 Introduction to Hugging Face Spaces (p. 411)
- 14.5 Creating a Basic Voilà Application (p. 412)
- 14.6 Creating an Advanced Web Application with Solara (p. 422)
- 14.7 Key Takeaways (p. 430)
- 14.8 Exercises (p. 430)

---

## Observações sobre o livro

- Livro é 100% aplicado a dados espaciais/geoespaciais com DuckDB — não há capítulos "genéricos" de DuckDB não-espacial para descartar; praticamente toda a estrutura é relevante em algum grau para sensoriamento remoto.
- Extensão spatial: instalação/carregamento coberto em várias seções (2.6, 3.5, 6.5.1, 7.5, 8.4-8.6), sempre pelo padrão `con.install_extension("spatial")` + `con.load_extension("spatial")`.
- Extensão httpfs (para S3/HTTP): mencionada em 4.10.3, 4.13.3, 12.11.2, 13.7 — necessária para ler Parquet/GeoParquet remoto direto de bucket, sem download local.
- Extensão H3 (community, não oficial): capítulo 12.11, usada para agregação espacial em grid hexagonal de datasets globais (2.5 bilhões de edifícios no exemplo do livro via Overture Maps).
- Datasets de exemplo usados no livro: cities.parquet/csv (pontos), NYC spatial data (nyc_data.db: subway stations, neighborhoods, census blocks, streets, homicides), US National Wetlands Inventory, Overture Maps building footprints (S3, GeoParquet particionado), NYC TLC taxi trips.
- Autor também tem outro livro citado como pré-requisito: "Introduction to GIS Programming" (Qiusheng Wu, 2025) — não processado aqui.
