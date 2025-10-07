# LST Image Downloader for France

## 🎯 Overview

This project provides a set of Python scripts to automate the download and processing of Land Surface Temperature (LST) satellite images for any city in France.

It is designed to be user-friendly: you only need to configure a few variables (target cities, date range, etc.) in a configuration file, and the main script will handle the rest.

---

## ✨ Features

* **Automated Downloading**: Fetches satellite imagery using `pystac-client` from a specified date range.
* **Data Conversion**: Converts raw LST data into Celsius for easier analysis.
* **Geospatial Clipping**: Automatically clips the downloaded images to the precise boundaries of the selected cities.

**Main libraries used:**
* `pystac-client` for data searching and downloading.
* `rasterio` and `geopandas` for geospatial data processing.

---

## 🚀 How to Use

### 1. Prerequisites

Before running the code, you need a shapefile containing the administrative boundaries of French cities. This file is essential for selecting and clipping the images.

**You can download the required file here: https://www.data.gouv.fr/datasets/decoupage-administratif-communal-francais-issu-d-openstreetmap/

This file should contain a column named "nom" with the city names.

### 2. Project Structure

The code is organized into three main files:

* `config.py` : Contains all the user-configurable parameters.
* `main.py` : The main script that you need to run to start the process.
* `functions.py` : A utility file containing all the core functions used by `main.py`.

### 3. Configuration

Open the `config.py` file and edit the following variables to match your needs:

* **`SHAPEFILE_PATH`**: The file path to your city boundaries shapefile.
    ```python
    SHAPEFILE_PATH = "path/to/your/contour-ville.shp"
    ```

* **`OUTPUT_DIRECTORY`**: The path to the folder where the processed images will be saved.
    * *Note: Saved images will be named using the format: `CityName_CaptureDate_ImageID`.*
    ```python
    OUTPUT_DIRECTORY = "path/to/your/downloaded_images/"
    ```

* **`CITIES_TO_PROCESS`**: A Python list of city names you want to process. These names must exactly match those in the shapefile's "nom" column.
    ```python
    CITIES_TO_PROCESS = ["Paris", "Marseille", "Lyon"]
    ```

* **`DATE_RANGE`**: The time interval for the image search, formatted as `'YYYY-MM-DD/YYYY-MM-DD'`.
    ```python
    DATE_RANGE = "2024-01-01/2024-03-31"
    ```

### 4. Running the Script

Once the configuration is set, run the main script from your terminal:

```bash
python main.py
