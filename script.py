#Python Script to create WWA Maps for each CWA

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import matplotlib.patches as mpatches
import math
import textwrap as tw
import time 
import requests
import gc
from datetime import datetime, timezone

#create dataframe with columns: ["WFO", "Min_Lat", "Max_Lat", "Min_Lon", "Max_Lon"]

def toMercator(lat: float, lon: float) -> tuple [float, float]:
        lat_max = 85.0511
        earth_rad = 6378137.0

        lat = max(min(lat, lat_max), -lat_max)

        x = earth_rad * math.radians(lon)
        y = earth_rad * math.log(math.tan((math.pi/4.0) + (math.radians(lat)/ 2.0)))

        return x,y


#establish CWA Bounding Boxes ... I'll make these into a csv or something later
cwa_bounding_boxes_WR = [
    ("BOI", 40.89, 46.29, -120.67, -113.21),
    ("BYZ", 42.69, 48.59, -111.77, -103.32),
    ("EKA", 38.10, 42.54, -126.29, -120.47),
    ("FGZ", 32.87, 37.58, -114.08, -108.32),
    ("GGW", 45.63, 49.86, -109.61, -103.32),
    ("HNX", 34.19, 38.75, -122.27, -116.60),
    ("LKN", 37.42, 42.58, -120.05, -113.32),
    ("LOX", 32.16, 36.41, -122.07, -116.92),
    ("MFR", 39.97, 44.90, -125.33, -118.64),
    ("MSO", 43.71, 49.47, -118.69, -110.29),
    ("MTR", 35.20, 39.42, -124.53, -119.22),
    ("OTX", 44.80, 49.98, -121.90, -114.24),
    ("PDT", 43.08, 48.08, -122.81, -115.66),
    ("PIH", 41.34, 45.49, -116.02, -110.32),
    ("PQR", 42.91, 47.29, -125.90, -119.70),
    ("PSR", 29.81, 36.44, -117.20, -109.28),
    ("REV", 36.89, 42.53, -122.99, -115.64),
    ("SEW", 45.81, 49.54, -125.49, -119.93),
    ("SGX", 31.92, 35.41, -119.13, -114.93),
    ("SLC", 36.42, 42.54, -115.93, -108.00),
    ("STO", 36.56, 41.73, -124.67, -118.00),
    ("TFX", 43.84, 49.47, -115.26, -107.04),
    ("TWC", 30.12, 34.95, -114.06, -108.32),
    ("VEF", 33.23, 39.43, -119.51, -111.81),
]

cwa_bounding_boxes_CR = [
    ("ABR", 42.11, 47.32, -102.72, -95.38),
    ("APX", 43.29, 47.27, -87.62, -81.96),
    ("ARX", 41.97, 45.89, -94.04, -88.60),
    ("BIS", 45.16, 49.71, -104.39, -97.66),
    ("BOU", 37.32, 42.14, -107.60, -101.33),
    ("CYS", 39.71, 44.72, -108.65, -101.89),
    ("DDC", 36.02, 40.07, -102.77, -97.62),
    ("DLH", 44.72, 49.32, -95.51, -88.76),
    ("DMX", 40.02, 44.02, -96.56, -91.17),
    ("DTX", 41.16, 44.59, -85.85, -81.18),
    ("DVN", 39.64, 43.20, -93.16, -88.41),
    ("EAX", 37.39, 41.21, -96.50, -91.57),
    ("FGF", 45.23, 49.87, -100.57, -93.69),
    ("FSD", 41.17, 45.62, -100.26, -94.13),
    ("GID", 38.56, 42.28, -101.23, -96.32),
    ("GJT", 36.41, 41.55, -111.85, -105.24),
    ("GLD", 37.39, 41.27, -103.90, -98.88),
    ("GRB", 43.33, 46.83, -91.04, -86.08),
    ("GRR", 41.53, 44.70, -87.50, -83.17),
    ("ICT", 35.96, 40.22, -99.77, -94.35),
    ("ILX", 38.00, 41.78, -91.67, -86.74),
    ("IND", 37.85, 41.28, -88.51, -84.05),
    ("IWX", 39.50, 43.01, -87.82, -83.15),
    ("JKL", 35.74, 39.34, -85.79, -81.24),
    ("LBF", 39.43, 43.87, -103.52, -97.57),
    ("LMK", 35.87, 39.63, -87.86, -83.11),
    ("LOT", 39.85, 43.03, -90.43, -86.18),
    ("LSX", 36.47, 40.85, -93.58, -87.96),
    ("MKX", 41.70, 44.75, -91.15, -86.97),
    ("MPX", 42.34, 47.45, -97.18, -89.96),
    ("MQT", 44.34, 48.89, -91.14, -84.51),
    ("OAX", 39.44, 43.41, -99.26, -93.97),
    ("PAH", 35.10, 39.79, -91.95, -86.04),
    ("PUB", 35.58, 40.72, -107.87, -101.32),
    ("RIW", 40.45, 45.51, -112.00, -105.07),
    ("SGF", 35.39, 39.76, -95.81, -90.29),
    ("TOP", 37.33, 40.69, -98.66, -94.33),
    ("UNR", 41.93, 46.94, -106.29, -99.27),
]

cwa_bounding_boxes_SR = [
    ("ABQ", 31.66, 37.81, -109.77, -102.27),
    ("AMA", 34.04, 37.68, -103.77, -99.28),
    ("BMX", 30.97, 35.14, -89.14, -84.17),
    ("BRO", 25.25, 27.94, -99.80, -96.79),
    ("CRP", 25.78, 30.49, -100.93, -95.60),
    ("EPZ", 29.64, 34.43, -109.77, -104.12),
    ("EWX", 26.70, 32.47, -102.48, -95.84),
    ("FFC", 31.16, 35.58, -86.45, -81.15),
    ("FWD", 29.83, 34.59, -100.00, -94.38),
    ("HGX", 27.75, 32.21, -98.23, -93.08),
    ("HUN", 32.92, 36.32, -88.93, -84.79), 
    ("JAN", 30.25, 34.75, -92.87, -87.53),
    ("JAX", 28.33, 32.58, -84.68, -79.74), 
    ("KEY", 23.27, 26.58, -83.41, -79.76),
    ("LCH", 28.21, 32.60, -95.46, -90.36),
    ("LIX", 28.03, 32.24, -92.55, -87.67),
    ("LUB", 31.96, 35.72, -103.79, -99.27),
    ("LZK", 32.55, 37.08, -95.37, -89.85),
    ("MAF", 28.34, 34.17, -106.23, -99.40),
    ("MEG", 33.05, 37.21, -93.08, -86.99),
    ("MFL", 24.84, 27.49, -82.42, -79.46),
    ("MLB", 26.31, 30.06, -83.14, -78.89),
    ("MOB", 29.27, 33.24, -90.06, -85.42),
    ("MRX", 33.79, 38.37, -86.60, -80.88),
    ("OHX", 33.85, 37.78, -88.79, -83.94),
    ("OUN", 32.79, 37.58, -100.79, -94.93),
    ("SHV", 30.41, 35.10, -96.56, -90.97),
    ("SJT", 29.53, 34.12, -103.10, -97.69),
    ("SJU", 15.78, 20.38, -68.68, -63.84),
    ("TAE", 28.49, 32.76, -87.12, -82.15),
    ("TBW", 25.65, 30.23, -84.65, -79.46),
    ("TSA", 33.26, 37.57, -97.83, -92.53),
]

cwa_bounding_boxes_ER = [
    ("AKQ", 35.20, 39.29, -79.46, -74.32),
    ("ALY", 40.89, 44.64, -76.37, -71.27),
    ("BGM", 40.35, 44.14, -78.61, -73.50),
    ("BOX", 40.50, 43.50, -73.53, -69.48),
    ("BTV", 42.29, 45.91, -76.18, -71.13),
    ("BUF", 40.95, 45.39, -80.49, -74.39),
    ("CAE", 32.14, 35.72, -83.37, -79.06),
    ("CAR", 43.95, 47.58, -71.25, -66.05),
    ("CHS", 30.51, 34.26, -82.98, -78.55),
    ("CLE", 39.08, 43.38, -84.61, -78.89),
    ("CTP", 38.84, 42.84, -80.34, -75.04),
    ("GSP", 32.93, 37.27, -84.76, -79.46),
    #("GUM", 12.53, 19.50, 141.61, 148.86),
    ("GYX", 42.57, 46.10, -73.02, -68.08),
    ("ILM", 32.28, 35.77, -81.01, -76.80),
    ("ILN", 37.73, 41.38, -86.17, -81.44), 
    ("LWX", 36.70, 40.52, -80.23, -75.34),
    ("MHX", 33.62, 37.03, -78.92, -74.74),
    ("OKX", 39.42, 42.75, -75.48, -71.07),
    ("PBZ", 38.39, 42.18, -82.96, -77.99),
    ("PHI", 37.88, 41.90, -77.82, -72.59),
    #("PPG", -15.26, -10.37, -172.10, -167.09),
    #("PQE", -3.02, -15.61, 154.06, 172.88),
    #("PQW", -5.51, 18.31, 130.40, 154.55),
    ("RAH", 33.61, 37.46, -81.24, -76.51),
    ("RLX", 36.30, 40.56, -84.06, -78.63),
    ("RNK", 35.07, 39.15, -82.64, -77.52),
]

cwa_bounding_boxes_AK = [
    ("AFG", 59.43, 72.32, -172.57, -140.28),
    ("AJK", 53.38, 61.58, -144.62, -129.27),
]

#set ALL NWS warnings/hazards and their color and draw order
draw_order = [
    ('Tsunami Warning', 'tomato', 109),
    ('Tornado Warning', 'red', 108),
    ('Extreme Wind Warning', 'darkorange', 107),
    ('Severe Thunderstorm Warning', 'orange', 106),
    ('Flash Flood Warning', 'darkred', 105),
    ('Flash Flood Statement', 'darkred', 104),
    ('Severe Weather Statement', 'aqua', 103), 
    ('Shelter in Place Warning', 'salmon', 102),
    ('Evacuation Immediate', 'chartreuse', 101),
    ('Civil Danger Warning', 'lightpink', 100),
    ('Nuclear Power Plant Warning', 'indigo', 99),
    ('Radiological Hazard Warning', 'indigo', 98),
    ('Hazardous Materials Warning', 'indigo', 97),
    ('Fire Warning', 'sienna', 96),
    ('Civil Emergency Message', 'lightpink', 95),
    ('Law Enforcement Warning', 'silver', 94),
    ('Storm Surge Warning', 'darkpurple', 93),
    ('Hurricane Force Wind Warning', 'indianred', 92),
    ('Hurricane Warning', 'crimson', 91),
    ('Typhoon Warning', 'crimson', 90),
    ('Special Marine Warning', 'orange', 89),
    ('Blizzard Warning', 'orangered', 88),
    ('Snow Squall Warning', 'mediumvioletred', 87),
    ('Ice Storm Warning', 'darkmagenta', 86),
    ('Heavy Freezing Spray Warning', 'deepskyblue', 85),
    ('Winter Storm Warning', 'hotpink', 84),
    ('Lake Effect Snow Warning', 'darkcyan', 83),
    ('Dust Storm Warning', 'bisque', 82),
    ('Blowing Dust Warning', 'bisque', 81),
    ('High Wind Warning', '#DAA520', 80),
    ('Tropical Storm Warning', '#B22222', 79),
    ('Storm Warning', '#9400D3', 78),
    ('Tsunami Advisory', '#D2691E', 77),
    ('Tsunami Watch', '#FF00FF', 76),
    ('Avalanche Warning', '#1E90FF', 75),
    ('Earthquake Warning', '#8B4513', 74),
    ('Volcano Warning', '#2F4F4F', 73),
    ('Ashfall Warning', '#A9A9A9', 72),
    ('Flood Warning', '#00FF00', 71),
    ('Coastal Flood Warning', '#228B22', 70),
    ('Lakeshore Flood Warning', '#228B22', 69),
    ('Ashfall Advisory', '#696969', 68),
    ('High Surf Warning', '#228B22', 67),
    ('Extreme Heat Warning', '#C71585', 66),
    ('Tornado Watch', '#FFFF00', 65),
    ('Severe Thunderstorm Watch', '#DB7093', 64),
    ('Flash Flood Watch', '#2E8B57', 63), 
    ('Gale Warning', '#DDA0DD', 62),
    ('Flood Statement', '#00FF00', 61),
    ('Extreme Cold Warning', '#0000FF', 60),
    ('Freeze Warning', '#483D8B', 59),
    ('Red Flag Warning', '#FF1493', 58),
    ('Storm Surge Watch', '#DB7FF7', 57),
    ('Hurricane Watch', '#FF00FF', 56),
    ('Hurricane Force Wind Watch', '#9932CC', 55),
    ('Typhoon Watch', '#FF00FF', 54),
    ('Tropical Storm Watch', '#F08080', 53),
    ('Storm Watch', '#FFE4B5', 52),
    ('Tropical Cyclone Local Statement', '#FFE4B5', 51),
    ('Winter Weather Advisory', '#7B68EE', 50),
    ('Avalanche Advisory', '#CD853F', 49),
    ('Cold Weather Advisory', '#AFEEEE', 48),
    ('Heat Advisory', '#FF7F50', 47),
    ('Flood Advisory', '#00FF7F', 46),
    ('Coastal Flood Advisory', '#7CFC00', 45),
    ('Lakeshore Flood Advisory', '#7CFC00', 44),
    ('High Surf Advisory', '#BA55D3', 43),
    ('Dense Fog Advisory', '#708090', 42),
    ('Dense Smoke Advisory', '#F0E68C', 41), 
    ('Small Craft Advisory', '#D8BFD8', 40),
    ('Brisk Wind Advisory', '#D8BFD8', 39),
    ('Hazardous Seas Warning', '#D8BFD8', 38),
    ('Dust Advisory', '#BDB76B', 37),
    ('Blowing Dust Advisory', '#BDB76B', 36),
    ('Lake Wind Advisory', '#D2B48C', 35),
    ('Wind Advisory', '#D2B48C', 34),
    ('Frost Advisory', '#6495ED', 33),
    ('Freezing Fog Advisory', '#008080', 32),
    ('Freezing Spray Advisory', '#00BFFF', 31),
    ('Low Water Advisory', '#A52A2A', 30),
    ('Local Area Emergency', '#C0C0C0', 29),
    ('Winter Storm Watch', '#4682B4', 28),
    ('Rip Current Statement', '#40E0D0', 27),
    ('Beach Hazards Statement', '#40E0D0', 26),
    ('Gale Watch', '#FFC0CB', 25),
    ('Avalanche Watch', '#F4A460', 24),
    ('Hazardous Seas Watch', '#483D8B', 23),
    ('Heavy Freezing Spray Watch', '#BC8F8F', 22),
    ('Flood Watch', '#2E8B57', 21),
    ('Coastal Flood Watch', '#66CDAA', 20), 
    ('Lakeshore Flood Watch', '#66CDAA', 19),
    ('High Wind Watch', '#B8860B', 18),
    ('Extreme Heat Watch', '#800000', 17), 
    ('Extreme Cold Watch', '#5F9EA0', 16), 
    ('Freeze Watch', '#00FFFF', 15),
    ('Fire Weather Watch', '#FFDEAD', 14),
    ('Extreme Fire Danger', '#E9967A', 13),
    ('911 Telephone Outage', '#C0C0C0', 12),
    ('Coastal Flood Statement', '#6B8E23', 11),
    ('Lakeshore Flood Statement', '#6B8E23', 10),
    ('Special Weather Statement', '#FFE4B5', 9),
    ('Marine Weather Statement', '#FFDAB9', 8),
    ('Air Quality Alert', '#808080', 7),
    ('Air Stagnation Advisory', '#808080', 6),
    ('Hazardous Weather Outlook', '#EEE8AA', 5),
    ('Hydrologic Outlook', '#90EE90', 4),
    ('Short Term Forecast','#98FB98', 3),
    ('Administrative Message', '#C0C0C0', 2),

]

region_boxes = [
     ("AK", "50", "72.9", "-180", "-129"),
     ("ER", "30.1", "47.6", "-86.5", "-65.51"),
     ("CR", "35", "50", "-112.2", "-81"),
     ("SR", "15.3", "38.6", "-110", "-63.7"),
     ("WR", "29.5", "50", "-126.5", "-103.1"),
     ("HFO", "17.32", "23.77", "-160.97", "-154.09"),
]

cwa_bounding_boxes_HI = [
     ("HFO", 17.32, 23.77, -160.97, -154.09),
]

region_boxes = pd.DataFrame(region_boxes, columns = ["Region", "MinLat", "MaxLat", "MinLon", "MaxLon"])

cwa_bboxes_ER = pd.DataFrame(cwa_bounding_boxes_ER, columns = ["WFO", "MinLat", "MaxLat", "MinLon", "MaxLon"])
cwa_bboxes_CR = pd.DataFrame(cwa_bounding_boxes_CR, columns = ["WFO", "MinLat", "MaxLat", "MinLon", "MaxLon"])
cwa_bboxes_SR = pd.DataFrame(cwa_bounding_boxes_SR, columns = ["WFO", "MinLat", "MaxLat", "MinLon", "MaxLon"])
cwa_bboxes_WR = pd.DataFrame(cwa_bounding_boxes_WR, columns = ["WFO", "MinLat", "MaxLat", "MinLon", "MaxLon"])
cwa_bboxes_AK = pd.DataFrame(cwa_bounding_boxes_AK, columns = ["WFO", "MinLat", "MaxLat", "MinLon", "MaxLon"])
cwa_bboxes_HI = pd.DataFrame(cwa_bounding_boxes_HI, columns = ["WFO", "MinLat", "MaxLat", "MinLon", "MaxLon"])
 

countyBoundariesURL = "https://raw.githubusercontent.com/loganpowell/census-geojson/refs/heads/master/GeoJSON/500k/2022/county.json"
stateBoundariesURL = "https://raw.githubusercontent.com/loganpowell/census-geojson/refs/heads/master/GeoJSON/500k/2022/state.json"
cwaBoundariesFile = "C:/Users/ecolo/OneDrive/Documents/coding projects/wwaMaps/files/nws_CWAs.geojson"

countyBoundaries = gpd.read_file(countyBoundariesURL)
stateBoundaries = gpd.read_file(stateBoundariesURL)
cwaBoundaries = gpd.read_file(cwaBoundariesFile)



#start loop here

for row in region_boxes.itertuples():
        region = row.Region

        print("Grabbing for " + region + "!")

        minLat = region_boxes.loc[region_boxes['Region'] == region, "MinLat"].iloc[0]
        minLon = region_boxes.loc[region_boxes['Region'] == region, "MinLon"].iloc[0]

        maxLat = region_boxes.loc[region_boxes['Region'] == region, "MaxLat"].iloc[0]
        maxLon = region_boxes.loc[region_boxes['Region'] == region, "MaxLon"].iloc[0]

        apiWWA_URL = "https://mapservices.weather.noaa.gov/eventdriven/rest/services/WWA/watch_warn_adv/MapServer/1/query?where=1%3D1&text=&objectIds=&geometry="+minLon + "," + minLat + "," + maxLon + "," + maxLat + "&geometryType=esriGeometryEnvelope&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=*&f=geojson"
        
        print("pulling from " + apiWWA_URL)

        max_attempts = 5
        wait_time = 10

        wwas = gpd.read_file(apiWWA_URL)

        if wwas.empty:
             for attempts in range(1, max_attempts + 1):
                print("Empty WWA Map returned! Retrying ... in " + str(wait_time))
                time.sleep(wait_time)
                wwas = gpd.read_file(apiWWA_URL)
                if not wwas.empty:
                     print("succesfully pulled WWAs!")
                     break

                if attempts > max_attempts:
                    print("Either there are no active hazards or the API is being silly")
                
             

        #and now we plot for the region cwa

        if region == "AK":
             cwa_bboxes = cwa_bboxes_AK
        elif region == "ER":
            cwa_bboxes = cwa_bboxes_ER
        elif region == "CR":
             cwa_bboxes = cwa_bboxes_CR
        elif region == "SR":
             cwa_bboxes = cwa_bboxes_SR
        elif region == "WR":
             cwa_bboxes = cwa_bboxes_WR
        elif region == "HFO":
             cwa_bboxes = cwa_bboxes_HI


        for row in cwa_bboxes.itertuples():

                wfo = row.WFO
                min_lon = str(cwa_bboxes.loc[cwa_bboxes['WFO'] == wfo, "MinLon"].iloc[0])
                min_lat = str(cwa_bboxes.loc[cwa_bboxes['WFO'] == wfo, "MinLat"].iloc[0])
                max_lon = str(cwa_bboxes.loc[cwa_bboxes['WFO'] == wfo, "MaxLon"].iloc[0])
                max_lat = str(cwa_bboxes.loc[cwa_bboxes['WFO'] == wfo, "MaxLat"].iloc[0])

                minLat = cwa_bboxes.loc[cwa_bboxes['WFO'] == wfo, "MinLat"].iloc[0]
                minLon = cwa_bboxes.loc[cwa_bboxes['WFO'] == wfo, "MinLon"].iloc[0]
                maxLat = cwa_bboxes.loc[cwa_bboxes['WFO'] == wfo, "MaxLat"].iloc[0]
                maxLon = cwa_bboxes.loc[cwa_bboxes['WFO'] == wfo, "MaxLon"].iloc[0]

                minCoords = toMercator(minLat, minLon)
                maxCoords = toMercator(maxLat, maxLon)

                minx, miny = minCoords
                maxx, maxy = maxCoords

                cropped_wwas = wwas.cx[minLon:maxLon, minLat:maxLat]

                fig, ax = plt.subplots(figsize = (800, 600, "px"))
                ax.set_anchor("SW")
                fig.subplots_adjust(left = (25/800), right = ((800-25/800)), top = ((600-25)/600), bottom = (25/600))

                county = countyBoundaries.to_crs(3857)
                state = stateBoundaries.to_crs(3857)
                cwa = cwaBoundaries.to_crs(3857)
                local_wwas = cropped_wwas.to_crs(3857)

                
                county.boundary.plot(ax=ax, color = 'lightgrey', zorder = 110, linewidth = 0.5)
                state.boundary.plot(ax=ax, color = 'dimgrey', zorder = 111, linewidth = 0.6)
                cwa.boundary.plot(ax=ax, color = 'black', zorder = 112, linewidth = 0.9)

                #declare/initialize the "is the wfo hazards dataframe empty? y/n" variable (0 = n, 1 = y). By default we assume it isn't empty.
                wfo_hazard_empty = 0
                not_wfo_hazard_empty = 0

                #create hazard dataframe and leave it as empty at first, if local_wwa isn't empty then it should populate later on
                #this is to prevent ... say ... the legend showing BIS issued a gale warning to pull an example completely out of thin air
                #and not something I saw when testing this code for the zillionth time.

                #this is how you know this shit isn't vibecoded with gemini or something

                all_active_hazards = [] #declare all_active_hazards as an empty df
                active_hazards = [] #declare active_hazards as an empty df
                hazard_handles_local = []
                hazard_handles_not_local = []

                #if the wwa json isn't empty, then plot it

                if not wwas.empty:
                        for category, color, z in draw_order:
                            subset = local_wwas[local_wwas["prod_type"] == category]
                            if not subset.empty:
                                subset.plot(ax = ax,
                                            color = color,
                                            zorder = z,
                                            label = category)

                        all_hazards = pd.DataFrame(draw_order, columns = ["Hazard", "Color", "Z"]) #create df out of draw_order

                        all_active_hazards = local_wwas[local_wwas["prod_type"].isin(all_hazards["Hazard"])]


                        active_hazards = all_active_hazards.drop_duplicates(subset=["prod_type", "wfo"])

                        active_hazards_subset = active_hazards[["prod_type", "wfo"]]

                        all_hazards_subset = all_hazards[["Hazard", "Color"]]

                        active_hazards_legend_join = pd.merge(active_hazards_subset,
                                                        all_hazards_subset,
                                                        left_on = "prod_type",
                                                        right_on = "Hazard",
                                                        how = "inner"
                                                        )

                        active_hazards_legend = active_hazards_legend_join.drop(columns=["prod_type"])

                        #print("All Active Hazards: " + active_hazards_legend["Hazard"])
                        
                        if region == "AK": 
                             wfo_4char = 'P'+wfo
                        else: 
                             wfo_4char = 'K'+wfo

                        wfo_hazards = active_hazards_legend[active_hazards_legend["wfo"] == wfo_4char].drop_duplicates(subset = ["Hazard"])
                        not_wfo_hazards_initial = active_hazards_legend[active_hazards_legend["wfo"] != wfo_4char].drop_duplicates(subset = ["Hazard"])

                        # print("WFO Hazards: " + wfo_hazards["Hazard"])
                        # print("Not in the WFO: " + not_wfo_hazards_initial["Hazard"])
                        not_wfo_hazards = not_wfo_hazards_initial[~not_wfo_hazards_initial["Hazard"].isin(wfo_hazards["Hazard"])]

                        hazard_handles_local = [
                            mpatches.Patch(color = row['Color'], label = tw.fill(row['Hazard'], width = 20))
                            for _, row in wfo_hazards.iterrows()
                        ]

                        hazard_handles_not_local = [
                            mpatches.Patch(color = row['Color'], label = tw.fill(row['Hazard'], width = 20))
                            for _, row in not_wfo_hazards.iterrows()
                        ]

                        if wfo_hazards.empty: 
                             hazard_handles_local = [
                                mpatches.Patch(color = "none", label = 'No Active Hazards')
                                ]
                             wfo_hazard_empty = 1
                        elif not_wfo_hazards.empty:
                             hazard_handles_not_local = [
                                mpatches.Patch(color = "none", label = 'No Active Hazards')
                                ]                            
                             

                if local_wwas.empty:
                    hazard_handles_local = [
                        mpatches.Patch(color = "none", label = 'No Active Hazards')
                    ]

                    hazard_handles_not_local = [
                        mpatches.Patch(color = "none", label = "No Active Hazards")
                    ]

                    

                ax.set_xlim(minx, maxx)
                ax.set_ylim(miny, maxy)
                ax.set_yticks([])
                ax.set_xticks([])
                ax.set_ylabel(" ")
                ax.set_xlabel(" ")
                for spine in ax.spines.values():
                    spine.set_zorder(200)
                    spine.set_linewidth(1)

                leg = ax.legend(handles=hazard_handles_local, title = wfo + " Hazards", title_fontproperties={'weight': 'bold'}, loc = "upper left", bbox_to_anchor = (1, 1))
                bottomleg = ax.legend(handles=hazard_handles_not_local, title = "Other WFOs Hazards", title_fontproperties={'weight': 'bold'}, loc = "lower left", bbox_to_anchor = (1,0))

                if local_wwas.empty:
                    leg = ax.legend(handles=hazard_handles_local, 
                                    title = wfo + " Hazards", 
                                    title_fontproperties={'weight': 'bold'}, 
                                    loc = "upper left", 
                                    bbox_to_anchor = (1, 1),
                                    handlelength = 0,
                                    handleheight = 0)
                    bottomleg = ax.legend(handles=hazard_handles_not_local, 
                                        title = "Other WFOs Hazards", 
                                        title_fontproperties={'weight': 'bold'}, 
                                        loc = "lower left", 
                                        bbox_to_anchor = (1,0),
                                        handlelength = 0,
                                        handleheight = 0)
                elif wfo_hazard_empty == 1 and not_wfo_hazard_empty == 0:
                     leg = ax.legend(handles=hazard_handles_local, 
                                        title = wfo + " Hazards", 
                                        title_fontproperties={'weight': 'bold'}, 
                                        loc = "upper left", 
                                        bbox_to_anchor = (1, 1),
                                        handlelength = 0,
                                        handleheight = 0)
                     bottomleg = ax.legend(handles=hazard_handles_not_local, 
                                          title = "Other WFOs Hazards", 
                                          title_fontproperties={'weight': 'bold'}, 
                                          loc = "lower left", 
                                          bbox_to_anchor = (1,0))
                    
                elif not_wfo_hazard_empty == 1 and wfo_hazard_empty == 0:
                     leg = ax.legend(handles=hazard_handles_local, 
                                     title = wfo + " Hazards", 
                                     title_fontproperties={'weight': 'bold'}, 
                                     loc = "upper left", 
                                     bbox_to_anchor = (1, 1))

                     bottomleg = ax.legend(handles=hazard_handles_not_local, 
                                        title = "Other WFOs Hazards", 
                                        title_fontproperties={'weight': 'bold'}, 
                                        loc = "lower left", 
                                        bbox_to_anchor = (1, 0),
                                        handlelength = 0,
                                        handleheight = 0)

                leg.set_zorder(300)
                bottomleg.set_zorder(299)
                ax.add_artist(leg)
                timestamp_str = datetime.now(timezone.utc).strftime("Generated: %Y-%m-%d %H:%M %Z")
                ax.text(0.01, 0.02, timestamp_str, transform=ax.transAxes, fontsize = 9, color = "black", zorder = 500,
                        bbox=dict(
                        facecolor="white", alpha=1, edgecolor="black"
                        ))
                plt.savefig("C:/Users/ecolo/Documents/SavedMaps/" + wfo + "_hazards.png", dpi = 100)

                print(wfo + " WWA Map Saved!")
                plt.close()

          
gc.collect()
