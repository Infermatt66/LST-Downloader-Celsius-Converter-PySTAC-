import geopandas as gpd
import numpy as np
from variable import *
import pystac_client
import requests
import planetary_computer
import rasterio
from io import BytesIO
from rasterio.mask import mask
def extract_city_geom(shapefile,listcity):
    """
This function apply a filter to select and extract geometry from a shapefile that contains all the france cities. 
Args : 
shapefile : Pathway to the french government shapefile
listcity = A list that contains the name of the city of interest
    """
    allcity = gpd.read_file(shapefile)
    ###Filter of the city of interest by name
    df_city = allcity[allcity.nom.isin(listcity)]
    ###Creation of the list
    list_geom_city = [geom for geom in df_city.geometry]
    return list_geom_city,df_city

# list_geom_city, df_city = extract_city_geom(city,list_city)


def create_catalog(url):
    """
Create a pystac catalog and a list that contains the collection name
Args :
url : url of the catalog
    """
    ### Create catalog
    catalog = pystac_client.Client.open(url)
    print(f"Connecté au catalogue : {catalog.title}")
    
    ###Create Collection List
    collections = catalog.get_collections()
    print("Liste des IDs des collections disponibles :")
    list_collection_name = []
    for collection in collections:
        # collection is an object pystac.Collection
        print(f"- {collection.id}")
        list_collection_name.append(collection.id)
    
    return catalog,list_collection_name

# catalog,list_collection_name = create_catalog(STAC_URL)
# print(list_collection_name)

def get_item_from_collection(catalog,collection_name,geometry,datetime):
    """
    Apply a filter on the collection to search for item. 
    Args : 
    catalog : catalog pystac
    collection_name : collection name of the catalog ex : "landsat-c2-l2"
    geometry : geometry type shapely.geometry.Polygon
    datetime : date ex : "2024-01-01/2024-12-10"
    """
    #The geometry is converted in en geoJSON
    geometry_json = geometry.__geo_interface__
    
    #Seach of item in the collection of the catalog
    search = catalog.search(
    collections=[collection_name], # ex : "landsat-c2-l2"
    intersects=geometry_json,
    datetime=datetime, # ex : "2024-01-01/2024-12-10"
    query=["eo:cloud_cover<5"],
    sortby=["+properties.eo:cloud_cover"]) # Metadata Cloud filter (lt = less than 5% of clouds))

    # Récupère tous les items correspondants sous forme de dictionnaire GeoJSON
    items_dict = search.item_collection_as_dict()
    # Tell the number of item 
    print(f"Number of items found : {len(items_dict['features'])}")

    items = list(search.items())
    
    return items

# items = get_item_from_collection(catalog,"landsat-c2-l2",list_geom_city[0],"2024-01-01/2024-12-10")


def get_asset_from_item(items): 
    """
    Print the different band available for the first items of a list of items
    Args :
    items : List of pystac items
    """
    first_items = items[0]
    for key, value in first_items.assets.items():
        print(f"keys : {key}, Title : {value.title}")



def delete_double(items): 
    itemset = set(items)
    listitem = list(itemset)
    return listitem


def download_item(item,bandname):
    """
    This function return an image in byte format. 
    #Argument
    item : one pystac item
    bandname : title of the asset (bandname) ex : bandname='lwir11' or bandname='red'
    """
    print(f"Downloading the original LST image...")
    signed_item = planetary_computer.sign(item)
    download_url = signed_item.assets[bandname].href
    response = requests.get(download_url)
    response.raise_for_status()
    return response

# item = items[0]

# response = download_item(item,bandname='lwir11')

# image = rasterio.open(BytesIO(response.content))

def clip_with_geometry(image, geoseries):
    """
    Clip a image open by rasterio with a geoseries. 
    Return a numpy array and a updated profile of the image

    Args:
        image: geotiff open with rasterio open.
        geoseries : 1 line of a geodataframe
    """
    #Get the image profile
    profile = image.profile
    #Apply the raster crs to the geoseries
    rastercrs = image.crs
    geometry = geoseries.geometry
    clip_geom = geometry.to_crs(rastercrs)
    # Crop the raster
    out_array, out_transform = mask(image, clip_geom, crop=True)
    # Update the metadata 
    profile.update({
        "driver": "GTiff",
        "height": out_array.shape[1],
        "width": out_array.shape[2],
        "transform": out_transform,
        "nodata": image.nodata 
    })

    return out_array, profile

# geoseries = df_city.iloc[[0]]

# cimage, profile = clip_with_geometry(image,geoseries)


def convert_lst_pystac_to_celsius(item,bandname,array,profile):
    """
    Convert a LST image from a pystac item in Celsius
    Args: 
    item : Pystac Item
    bandname : The name of the LST band
    array : A numpy array
    profile : The profile of the image 
    """
    # 1. Get the metadata from the pystac item
    scale = item.assets[bandname].extra_fields['raster:bands'][0]['scale']
    offset = item.assets[bandname].extra_fields['raster:bands'][0]['offset']
    nodata_original = item.assets[bandname].extra_fields['raster:bands'][0]['nodata']

    #2. Get the new nodata value
    if nodata_original is not None:
        new_nodata_value = (nodata_original * scale + offset) - 273.15
    else:
        new_nodata_value = None 

    # 4. Convert in Celsius
    print("Convert in Celsius...")
    celsius_array = (array * scale + offset) - 273.15

    # 5. Update the metadata
    # precise the data type float32
    profile.update(dtype=rasterio.float32, count=1, nodata=new_nodata_value)
    return celsius_array, profile

# celsius_array, celsius_profile = convert_lst_pystac_to_celsius(item,'lwir11',cimage,profile)

def write_raster_from_item(array,profile,path): 
    """
    Write an image
    Args : 
    array : numpy array
    profile : profile of an image 
    path: path of the download file
    """
    #Get metadata and filename
    print(f"Saving the converted file: '{path}'")

    #Write raster
    with rasterio.open(path, 'w', **profile) as dst:
        dst.write(array.astype(rasterio.float32))
    print("The image is registered.")

# write_raster_from_item(item,celsius_array,celsius_profile,'Toulouse')



