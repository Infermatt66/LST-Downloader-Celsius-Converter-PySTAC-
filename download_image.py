from variable import *
from lst_download_function import *
import os
#EXTRACT GEOMETRY OF CITY OF FRANCE
list_geom_city,df_city = extract_city_geom(city,list_city)

#CREATE CATALOG
#Create the STAC catalog that contains countless collection of different satellite data
catalog,list_collection_name = create_catalog(STAC_URL)

#print(list_collection_name) ###to see the name of the different collection

#EXTRACT ITEM FROM COLLECTION

for index in range(len(df_city)) :
    # Get the data for the function
    city_name = df_city.iloc[index].nom
    geom_shapely = df_city.iloc[index].geometry
    geoseries = df_city.iloc[[index]]
    
    
    items_collection = get_item_from_collection(catalog,"landsat-c2-l2",geom_shapely,date)

    for item in items_collection:
        
        filename = f"{city_name}_{item.datetime.strftime("%Y-%m-%d")}_{item.id}.tif"
        path = os.path.join(download_file,filename)

        #Download the band of interest in Byte
        response = download_item(item,bandname='lwir11')

        image = rasterio.open(BytesIO(response.content))

        #City contour clip
        clip_array, profile = clip_with_geometry(image,geoseries)
        #Convert the value in Celsius
        celsius_array, celsius_profile = convert_lst_pystac_to_celsius(item,'lwir11',clip_array,profile)

        #Register the image
        write_raster_from_item(celsius_array,celsius_profile,path)

#See the different bands available of the selected items
#get_asset_from_item(items)

